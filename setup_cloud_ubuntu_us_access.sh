#!/usr/bin/env bash
# One-time key login setup for the tailnet host "cloud-ubuntu-us" (100.100.250.100).
# Run it yourself in this session:   ! bash /mnt/c/Projects/Kaggle/setup_cloud_ubuntu_us_access.sh [remote_user]
# The password is typed by YOU at the ssh-copy-id prompt; it never passes through Claude.
set -u
HOST_NAME="cloud-ubuntu-us"
HOST_IP="100.100.250.100"
REMOTE_USER="${1:-}"
KEY="$HOME/.ssh/id_ed25519_claude_cloudus"

if [ -z "$REMOTE_USER" ]; then
  read -r -p "Remote username on $HOST_NAME (e.g. ubuntu or tanjil360): " REMOTE_USER
fi

echo "1) Checking that the host answers on SSH (port 22)..."
if ! timeout 8 bash -c "echo > /dev/tcp/$HOST_IP/22" 2>/dev/null; then
  cat <<EOF
Port 22 on $HOST_NAME ($HOST_IP) refused the connection, so no SSH server is listening there.
Open the VM's console (or any session you already have on it) and run:
    sudo apt-get update && sudo apt-get install -y openssh-server
    sudo systemctl enable --now ssh
    sudo systemctl status ssh --no-pager | head -5
If sshd listens on another port, run this script again after setting PORT=<port> in front of the command.
EOF
  [ -z "${PORT:-}" ] && exit 1
fi
PORT="${PORT:-22}"

echo "2) Creating a dedicated key (no passphrase, used only for this host)..."
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
[ -f "$KEY" ] || ssh-keygen -q -t ed25519 -N "" -C "claude-code-wsl-to-$HOST_NAME" -f "$KEY"

echo "3) Adding a Host entry to ~/.ssh/config (if missing)..."
if ! grep -q "^Host $HOST_NAME\$" "$HOME/.ssh/config" 2>/dev/null; then
  cat >> "$HOME/.ssh/config" <<EOF

Host $HOST_NAME
    HostName $HOST_IP
    Port $PORT
    User $REMOTE_USER
    IdentityFile $KEY
    IdentitiesOnly yes
EOF
fi

echo "4) Installing the public key on the host. Enter the remote password when asked:"
ssh-copy-id -i "$KEY.pub" -p "$PORT" -o StrictHostKeyChecking=accept-new "$REMOTE_USER@$HOST_IP" || exit 1

echo "5) Testing key login (no password should be asked)..."
ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST_NAME" 'echo "login ok: $(hostname) | $(whoami) | $(uname -sr)"; nproc; free -h | sed -n 2p; df -h / | tail -1'
echo
echo "Done. Tell Claude: 'cloud-ubuntu-us access is ready'."
