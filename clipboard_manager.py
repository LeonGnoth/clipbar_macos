#!/usr/bin/env python3
"""
Clipboard Manager - macOS Menu Bar App
Stores last 10 copied items with source info.
"""

import objc
from AppKit import (
    NSApplication,
    NSApp,
    NSApplicationActivationPolicyAccessory,
    NSMenu,
    NSMenuItem,
    NSObject,
    NSPasteboard,
    NSPasteboardTypeString,
    NSStatusBar,
    NSVariableStatusItemLength,
    NSWorkspace,
)
from Foundation import NSTimer, NSRunLoop, NSDefaultRunLoopMode
from PyObjCTools import AppHelper
from datetime import datetime

LOG = "/tmp/clipboard_manager.log"


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{msg}\n")


class ClipboardEntry:
    def __init__(self, content, source=None):
        self.content = content
        self.timestamp = datetime.now().strftime("%H:%M:%S")
        self.source = source or self._detect_source()

    def _detect_source(self):
        try:
            workspace = NSWorkspace.sharedWorkspace()
            app = workspace.frontmostApplication()
            return app.localizedName() if app else "Unknown"
        except Exception:
            return "Unknown"

    def preview(self, max_len=45):
        text = self.content.replace("\n", " ").strip()
        return text[:max_len] + "..." if len(text) > max_len else text

    def display(self):
        return f"[{self.timestamp}] {self.source} - {self.preview()}"


class AppDelegate(NSObject):
    def applicationDidFinishLaunching_(self, notification):
        log("applicationDidFinishLaunching_ called")
        self.setup()

    def setup(self):
        self.history = []
        self.max_entries = 10

        pb = NSPasteboard.generalPasteboard()
        self.last_change_count = pb.changeCount()

        # Create status bar item
        self.status_item = NSStatusBar.systemStatusBar().statusItemWithLength_(
            NSVariableStatusItemLength
        )
        self.status_item.setTitle_("CB")
        log(f"Status item created: {self.status_item}")

        # Build menu
        self._build_menu()

        # Timer to poll clipboard
        self.timer = NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            0.5, self, "checkClipboard:", None, True
        )
        log("Timer started, app is running")

    def _build_menu(self):
        menu = NSMenu.alloc().init()
        menu.setAutoenablesItems_(False)

        header = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "--- Clipboard History ---", None, ""
        )
        header.setEnabled_(False)
        menu.addItem_(header)
        menu.addItem_(NSMenuItem.separatorItem())

        if not self.history:
            empty = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "(empty - copy something!)", None, ""
            )
            empty.setEnabled_(False)
            menu.addItem_(empty)
        else:
            for i, entry in enumerate(self.history):
                title = f"{i+1}. {entry.display()}"
                item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                    title, "copyEntry:", ""
                )
                item.setTarget_(self)
                item.setTag_(i)
                item.setEnabled_(True)
                menu.addItem_(item)

        menu.addItem_(NSMenuItem.separatorItem())

        clear_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Clear History", "clearHistory:", ""
        )
        clear_item.setTarget_(self)
        menu.addItem_(clear_item)

        quit_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Quit", "quitApp:", "q"
        )
        quit_item.setTarget_(self)
        menu.addItem_(quit_item)

        self.status_item.setMenu_(menu)

    def checkClipboard_(self, timer):
        pb = NSPasteboard.generalPasteboard()
        current_count = pb.changeCount()

        if current_count != self.last_change_count:
            self.last_change_count = current_count
            content = pb.stringForType_(NSPasteboardTypeString)

            if content:
                if self.history and self.history[0].content == content:
                    return

                entry = ClipboardEntry(content)
                self.history.insert(0, entry)

                if len(self.history) > self.max_entries:
                    self.history.pop()

                self._build_menu()
                log(f"New entry: {entry.preview(30)}")

    @objc.IBAction
    def copyEntry_(self, sender):
        idx = sender.tag()
        if 0 <= idx < len(self.history):
            entry = self.history[idx]
            pb = NSPasteboard.generalPasteboard()
            pb.clearContents()
            pb.setString_forType_(entry.content, NSPasteboardTypeString)
            self.last_change_count = pb.changeCount()
            log(f"Copied back: {entry.preview(30)}")

    @objc.IBAction
    def clearHistory_(self, sender):
        self.history.clear()
        self._build_menu()

    @objc.IBAction
    def quitApp_(self, sender):
        NSApp.terminate_(self)


def main():
    with open(LOG, "w") as f:
        f.write("=== Clipboard Manager Starting ===\n")

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    log("Activation policy set")

    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)
    log("Delegate assigned, starting event loop")

    AppHelper.runEventLoop()


if __name__ == "__main__":
    main()
