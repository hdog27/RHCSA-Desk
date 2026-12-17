#!/bin/bash
# Read-only spot checks. Run as the regular student on A, root on B.
check() {
    local label=$1
    shift
    if "$@" >/dev/null 2>&1; then
        printf '  OK  %s\n' "$label"
    else
        printf 'LOOK  %s\n' "$label"
    fi
}
case "$1" in
A)
    check 'A has the lab address' bash -c "ip -4 -o addr | grep -Fq ' 192.0.2.10/24 '"
    check 'Text report matches input' cmp "$HOME/accounts.txt" <(grep nologin /etc/passwd; grep '^root:' /etc/passwd)
    check 'Archive holds matching content' cmp "$HOME/accounts.txt" <(tar -xOzf "$HOME/audit.tar.gz" accounts.txt)
    check 'Service script present' test -s "$HOME/services.sh"
    check 'tree package' rpm -q tree
    check 'Journal directory' test -d /var/log/journal
    check 'Daily cron entry' bash -c "crontab -l | grep -Fq '30 8 * * * /usr/bin/logger desk-daily'"
    check 'B serves the lab page' curl --noproxy '*' -fsS --max-time 5 http://192.0.2.20/desk.html
    ;;
B)
    check 'B hostname' test "$(hostnamectl --static)" = b.lab
    check 'B has the lab address' bash -c "ip -4 -o addr | grep -Fq ' 192.0.2.20/24 '"
    check 'SSH active' systemctl is-active sshd
    check 'SSH enabled' systemctl is-enabled sshd
    check 'Copy exists' test -s /home/learner/from-a
    check 'Group membership' bash -c 'id -nG deskuser | grep -qw deskops'
    check 'Shared directory' test "$(stat -c '%G %a' /srv/deskshare)" = 'deskops 2770'
    check 'Age policy and forced change before login' bash -c 'getent shadow deskuser | grep -q "^deskuser:[^:]*:0:[^:]*:90:"'
    check 'XFS mount' findmnt -t xfs -S /dev/deskvg/data -M /mnt/deskdata
    check '768 MiB LV' test "$(blockdev --getsize64 /dev/deskvg/data)" = 805306368
    check '128 MiB swap LV' test "$(blockdev --getsize64 /dev/deskvg/swaplab)" = 134217728
    check 'Swap enabled' bash -c 'swapon --noheadings --show=NAME | grep -Fxq /dev/mapper/deskvg-swaplab'
    check 'Text boot target' test "$(systemctl get-default)" = multi-user.target
    check 'Tuned active' systemctl is-active tuned
    check 'Web service enabled' systemctl is-enabled httpd
    check 'Web page label' matchpathcon -V /var/www/html/desk.html
    check 'HTTP NFS boolean' bash -c "getsebool httpd_use_nfs | grep -q ' on$'"
    ;;
*) echo 'Run bash check.sh A or bash check.sh B on the corresponding VM.'; exit 2 ;;
esac
echo 'Spot checks only. Test logins, scripts, persistence and exact content yourself.'
