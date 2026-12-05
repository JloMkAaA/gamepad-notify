function __gamepad_notify_pre --on-event fish_preexec
    set -g __gamepad_notify_started (date +%s)
end
function __gamepad_notify_post --on-event fish_postexec
    set -l rc $status
    if not set -q __gamepad_notify_started
        return
    end
    set -l elapsed (math (date +%s) - $__gamepad_notify_started)
    if test $elapsed -ge 5
        if test $rc -eq 0
            ~/.local/bin/gamepad-notify success 2>/dev/null
        else
            ~/.local/bin/gamepad-notify error 2>/dev/null
        end
    end
end
