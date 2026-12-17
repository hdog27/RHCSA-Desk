# RHCSA Desk

Practice RHEL 10 one task at a time. This independent project includes 141 study exercises, a 19-task two-VM mock and an optional bridge to the [RHCSA simulator](https://github.com/ambawatyuvaraj/rhcsa-exam-simulator). The mock uses original scenarios inspired by the [public EX200 objectives](https://www.redhat.com/en/services/training/ex200-red-hat-certified-system-administrator-rhcsa-exam). Its topology, timing and tasks are practice choices. It cannot predict any particular exam.

## Start here on Windows

In PowerShell with Git installed, run these once.

```powershell
git clone https://github.com/hdog27/RHCSA-Desk.git
cd RHCSA-Desk
start .\Desk.html
```

Use that same window to SSH to your existing RHEL VM as usual. No port forwarding, server, administrator privileges or simulator changes are needed for Study or Mock. Next time double-click Desk.html. Without Git, use Code → Download ZIP and extract it first.

- **EX200 objectives** links each published skill to worked exercises. For firewall practice start with the active zone, then compare live and saved rules, close a port, and try the two-host HTTP repair. Community study sources are linked in the map.
- **Study** lets you jump between topics. A star saves a bookmark. Show solution queues another try. Press Done when you can repeat it from memory.
- **Mock exam** runs for three hours, including time spent away from the page. The clock starts only when you confirm. It runs on Windows so guest reboots won't interrupt it. At zero you can review. Opened solutions are recorded. Finish early to start another attempt.
- **Reset progress** clears browser marks for a question, its module or all modules in the selected view. It keeps bookmarks and the mock clock. To clear a finished mock, start a fresh attempt.
- Browser data depends on the profile and page location. Export before moving or updating. Export covers Study only. Avoid editing the same session in multiple tabs.

## Check my work for LVM

Open an LVM exercise or the mock storage tasks and expand **Check my work · LVM**. These checks expect the exercise layout on B with one 4 GiB spare. The script reads disk metadata, mount state, active swap and fstab. It does not execute typed answers. A UUID entry is one check. Reboot and check the mount again to prove persistence.

**Offline** — Copy storage.py to the VM before isolating it. Run `sudo python3 storage.py` from that directory after each attempt. Enter the resulting LVM1 code in Desk and click Read result. The code contains only check outcomes and can be typed from the console.

**One-click over SSH** — On a reachable practice VM use a regular account. On Windows set an OpenSSH alias called desk-b for that account and VM, verify its host key and confirm `ssh desk-b hostname` works with key authentication. With Python 3.10+ installed on Windows, from the project directory run

```powershell
$desk = Start-Process python -ArgumentList 'controller.py' -PassThru -WindowStyle Hidden
```

Use the browser page it opens. Click Check desk-b over SSH. The loopback controller sends the bundled read-only storage.py to python3 on the guest. No password is stored and no guest service is needed. Without a visible logical volume an unprivileged check may report an unknown group. Use the offline method for that case. Keep the private controller URL to yourself. Stop it with `Stop-Process -Id $desk.Id`. No Proxmox configuration is needed for grading. This launch mode disables VM resets. The isolated exam bridge deliberately has no direct Windows SSH path.

## Prepare an offline paper once

Keep the existing simulator VM separate. Use two fresh disposable RHEL 10 VMs with distinct machine IDs and SSH host keys. Never do this on your Proxmox host, normal SSH target or an important guest. Only use test data. Have an editable GRUB menu and console access. Prepare software before isolating the machines.

1. Name the **Proxmox** guests **desk-a** and **desk-b**. Give each only the tag **desk-disposable** if using the optional controller. Use snapshot-capable disks, no passthrough or shared writable storage. Give B a new, empty 4 GiB extra disk. Confirm its identity in Hardware before any storage exercise.
2. On A prepare a regular student with sudo and a known password. Install openssh-clients, curl, cronie and tar. Attach a matching RHEL 10 full DVD ISO, mount it at /mnt/dvd and make that mount persistent. With /dev/sr0 verified as the DVD, create /mnt/dvd and use the fstab line `/dev/sr0 /mnt/dvd iso9660 ro,nofail 0 0`. Run `sudo systemctl daemon-reload` and `sudo mount /mnt/dvd`. Check for BaseOS and AppStream directories and a trusted RHEL RPM signing key. Leave tree uninstalled.
3. On B preinstall openssh-server, NetworkManager, firewalld, lvm2, xfsprogs, httpd, tuned and SELinux tools. Leave SELinux enforcing. Use a fresh installation with a locked root account or have someone set a lab-only password you don't know. A locked root can be given a new password in the recovery drill. Keep learner, deskuser and deskvg absent. On B's console as admin, stage the web exercise.

```bash
echo 'desk online' | sudo tee /var/www/html/desk.html
sudo chcon -t var_t /var/www/html/desk.html
sudo systemctl disable --now httpd sshd
sudo systemctl enable --now firewalld
sudo firewall-cmd --permanent --remove-service=http
sudo firewall-cmd --reload
```

4. Put a copy of check.sh on each machine if you want spot checks. Shut down the clones. In Proxmox connect each guest's **only NIC** to the same internal Linux bridge with no physical port, host IP, gateway, NAT or router. Do not touch the management bridge. This isolates both guests from the internet while Windows can still reach Proxmox. Leave them isolated for every attempt.
5. Using the consoles, configure A with 192.0.2.10/24 and no default gateway. On B use nmtui to turn off automatic connection for its lab profile, deactivate that profile and power off. Check that B starts without a usable lab address. A may need to ping B only after solving the networking task. During setup you can use a temporary administrative console account. Do the recovery exercise without using that account.
6. Shut down both and take matching **deskbase** snapshots in Proxmox. Start both clones and click Mock exam → Start practice exam. Start only resets the paper and clock. The physical isolation comes from the bridge. Restore deskbase before a new clean attempt. If a recovery relabel fixed the web label, verify it instead of breaking it again.

Work from the consoles at first. Once B has networking, SSH from A to B. This tests connectivity, authentication and file transfer. Direct SSH from Windows into these isolated machines is intentionally unavailable. A single existing VM is enough for ordinary Study.

After reboot run `bash check.sh A` as the student from A's home and `bash check.sh B` as root on B, adjusting the path to the script. LOOK means inspect the result. The checks assume the example layout and are partial. Mark results yourself in the mock.

## Optional VM reset buttons

The simplest path is the Proxmox Snapshots tab. Take matching snapshots before a question or module. To retry, shut down both guests and roll both back to those snapshots. A snapshot rolls back **every** later change, including work on other questions. There is no isolated undo for arbitrary system commands.

To use the buttons instead, install Python 3.10+ on Windows. Use an existing trusted OpenSSH alias named desk-pve for the Proxmox node hosting both VMs, with verified host key, noninteractive key authentication and permission to run the required qm commands. Do not grant broad host access just to enable buttons. If you lack suitable access, use the Proxmox UI. No API keys or passwords go into Desk.

From the project directory in PowerShell, substitute the two disposable VM IDs for 900 and 901 in A then B order.

```powershell
$desk = Start-Process python -ArgumentList 'controller.py','900','901' -PassThru -WindowStyle Hidden
```

The controller opens a separate local page at 127.0.0.1 on port 8731. Keep its private URL to yourself. Use this page consistently for checkpoint sessions. To stop the controller in that PowerShell session use `Stop-Process -Id $desk.Id`. For startup troubleshooting run `python controller.py 900 901` in the foreground.

- Shut down both clones before capture or restore. Check their names, IDs, tags and isolated NICs in Proxmox. The controller checks names, tags, stopped status and checkpoint presence. It cannot verify isolation or disk ownership.
- Expand **Reset progress & VM checkpoints**. Pick the scope, then Save checkpoint **before** starting work. It won't overwrite an existing checkpoint. Restore both VMs requires typing the checkpoint name. Start the clones manually afterward. Browser marks stay separate.
- Calls run sequentially. If one fails, inspect both snapshot trees before starting either VM. Snapshots use disk space. Manage and remove obsolete checkpoints through Proxmox.
- The controller is optional, intended for a trusted single-user workstation and lab. Stop it when finished. Never forward it. No agent is installed in Proxmox.

## Optional live simulator grading

This is the only mode that edits your existing simulator. Skip it for standalone Study and Mock. It runs the original grader for **the current practice paper only**. It cannot auto-grade arbitrary Study tasks. The CLI can still replace a paper. Back up first.

On the simulator VM clone this project, enter RHCSA-Desk and review install.py and routes.txt. Run `sudo python3 install.py --check` for a structural check, then `sudo python3 install.py` if compatible. It backs up /opt/rhcsa-sim/tui/exam_web.py. Stop only the old web viewer. With an existing practice paper, launch the viewer in the background on the VM.

```bash
sudo systemd-run --unit=desk-viewer --collect "$(command -v rhcsa-sim)" tui
```

From Windows use a single interactive SSH connection with a local forward, replacing the login and host.

```powershell
ssh -o ExitOnForwardFailure=yes -L 8200:127.0.0.1:8200 student@YOUR_VM
```

Open http://localhost:8200/ and choose Open Practice desk → Live lab. Keep typing in the same SSH window. After reboot restart the viewer. Don't expose a privileged simulator to your LAN. To undo, run `sudo systemctl stop desk-viewer`, then `sudo python3 install.py --remove` from the unchanged project folder before updating either project. Restart the original viewer as usual.

## Testing

Run `python -m unittest` in this directory for mocked checkpoint safeguards. No physical Proxmox host or RHEL guest is used by those tests. Validate on expendable clones before relying on automation.
