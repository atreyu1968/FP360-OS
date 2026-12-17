#!/bin/bash
# Only execute inside a disposable Debian container.
set -euo pipefail
test -f /.dockerenv
test "$(id -u)" = 0
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
test ! -e /var/lib/live/config/user-setup
if getent passwd fp360test >/dev/null; then exit 1; fi
mkdir -p /var/lib/live/config
export LIVE_CONFIG_CMDLINE="username=fp360test user-fullname=FP360-CI"
export LIVE_USERNAME=fp360test LIVE_USER_FULLNAME=FP360-CI
export LIVE_USER_DEFAULT_GROUPS="" LIVE_CONFIG_NOROOT=true
sh /usr/lib/live/config/0030-user-setup
getent passwd fp360test
test "$(id -u fp360test)" = 1000
test "$(stat -c %u /home/fp360test)" = 1000
test -f /var/lib/live/config/user-setup
case " $(id -nG fp360test) " in *" sudo "*) exit 1;; esac
before="$(getent passwd fp360test)"
sh /usr/lib/live/config/0030-user-setup
test "$before" = "$(getent passwd fp360test)"
echo 'Live account creation and second invocation verified'
