"""macOS integration (needs pyobjc-framework-Cocoa; every call is a safe no-op elsewhere).

* menu-bar app: no Dock icon, lives in the menu bar like a real assistant
* floats above full-screen Zoom / Teams / Meet windows and follows you across Spaces
"""
import sys

IS_MAC = sys.platform == "darwin"

# NSWindowCollectionBehavior / NSWindowLevel constants
_CAN_JOIN_ALL_SPACES = 1 << 0
_STATIONARY = 1 << 4
_FULLSCREEN_AUXILIARY = 1 << 8
_STATUS_LEVEL = 25   # NSStatusWindowLevel: above full-screen apps
_NORMAL_LEVEL = 0
_ACCESSORY = 1       # NSApplicationActivationPolicyAccessory


def menu_bar_only():
    """Hide the Dock icon (accessory app). Needed for floating over other apps' full-screen spaces."""
    if not IS_MAC:
        return False
    try:
        from AppKit import NSApplication
        NSApplication.sharedApplication().setActivationPolicy_(_ACCESSORY)
        return True
    except Exception:
        return False


def float_window(widget, on_top=True):
    """Pin the native NSWindow above everything, on every Space, including full-screen meetings."""
    if not IS_MAC:
        return False
    try:
        import objc
        ns_window = objc.objc_object(c_void_p=int(widget.winId())).window()
        if ns_window is None:
            return False
        if on_top:
            ns_window.setCollectionBehavior_(_CAN_JOIN_ALL_SPACES | _STATIONARY | _FULLSCREEN_AUXILIARY)
            ns_window.setLevel_(_STATUS_LEVEL)
        else:
            ns_window.setCollectionBehavior_(0)
            ns_window.setLevel_(_NORMAL_LEVEL)
        ns_window.setHidesOnDeactivate_(False)
        return True
    except Exception:
        return False  # pyobjc missing: Qt's own always-on-top still works (not over full-screen)
