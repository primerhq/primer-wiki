---
title: "Add a remote machine"
summary: "Admin: join one of your own machines to primer with primer-runner and run local, Docker and Kubernetes workspaces there."
audience: admin
order: 9
tools: [workspaces__create_workspace_provider, workspaces__list_workspace_provider_choices, workspaces__get_remote_machine, workspaces__delete_workspace_provider]
related: [workspaces/providers, workspaces/templates, workspaces/create-and-delete, workspaces/what-a-workspace-is]
---
## What it is
A remote machine is a computer of yours that you join to primer with `primer-runner`. Primer then creates workspaces there: in a plain folder on the machine, in Docker, or in a Kubernetes cluster the machine can reach. They behave like any other workspace: same files, same sessions, same tools. The machine dials primer and keeps one connection, so it can sit behind a home router or a firewall with no open inbound port. This page joins a machine and keeps it running.

## What you need
- On the machine: Python 3.12. On Windows, Python 3.12.4 or newer. Older Windows releases ignore the folder permissions the join writes, so `primer-runner` refuses to start on them.
- On the machine, at least one place for workspaces:
  - Local workspaces: Git, and a sandbox. macOS has one; on Linux install `bubblewrap`, and user namespaces must be allowed. On Windows install Git for Windows from https://gitforwindows.org. Windows has no sandbox, so the local kind runs `privileged` templates only; the Windows machines section below says how.
  - Docker workspaces: Docker, running. Docker on Windows is not tested yet.
  - Kubernetes workspaces: `kubectl`, a kubeconfig file and a namespace the machine may use. They stay off until the machine's owner turns them on.
- An admin on primer, to register the machine and make its join token.

## Concepts
- The machine holds its own key and settings in one folder, `~/.primer-runner` by default (`--folder` moves it). The folder is private to the owner: only the owner, SYSTEM and Administrators can read it on Windows, and only the owner on Linux and macOS.
- `runner.yaml` in that folder says what primer may do on this machine. Only the runner reads it, and primer cannot change it. Its policy wins: whatever it forbids, primer cannot do on that machine, however a template asks.
- The machine reports which workspace kinds it can run (`local`, `container`, `kubernetes`) and, for each it cannot, the reason. The kind of a template must be one the machine offers.
- A local workspace is a folder on the machine, and its commands run as the user who runs `primer-runner`, inside the machine's sandbox. The sandbox hides that user's home folder, the runner's own key and settings, and the other workspaces. It does not limit CPU, memory or disk, so a size on a local template is refused. A machine without a working sandbox refuses ordinary local templates.
- A `privileged` local template runs without the sandbox, with all the rights of that user. Two people must agree: an admin sets it on the template, and the machine's owner sets `local.allow_privileged`.
- Windows has no sandbox. A local workspace there runs with every right that Windows user has, so it can read and change everything that user can. Only `privileged` templates run, and only when `local.allow_privileged` is on. Use a dedicated Windows user for the machine, and give that user no more rights than the workspaces need. There is no terminal on Windows yet; the commands and the file tools work, a shell you attach does not.
- A Kubernetes workspace runs in the cluster, not on the machine. The machine uses only the kubeconfig its owner names in `runner.yaml`, never the user's default one, and reaches each pod with `kubectl port-forward`.
- Permission to use a machine is permission to run code on it. A new machine is private: only admins can use it until they grant it to others.
- The join token works once and lasts one hour. Primer stores only its hash. Making a new one removes the machine's current key and drops its live connection, so a machine that already joined goes offline until it joins again.

## How to
1. In the console, open the workspace providers page (the Workspace tab of the providers list) and choose New workspace. Set Provider backend to `Remote machine`, then a Machine name (1 to 80 characters, for example `office-pc`). The name is what primer calls the machine and shows when it is offline. This step needs an admin.
2. Saving the new machine opens the join view by itself. It makes one join token and shows three commands and that token:
   1. Install on the machine: `uv tool install "primer-ai[runner]"`.
   2. Join it: `primer-runner join https://your-primer.example.com`. It asks for the token at a hidden prompt, or reads it from standard input. Never put the token on the command line: every user of the machine can see command arguments.
   3. Start it: `primer-runner start`.
3. Copy the join token and paste it at the prompt on the machine. The join view then shows `Connected.` once the machine reaches primer.
4. Later, open the machine's panel with its Machine button in the provider list. It does not make a token; it shows the machine's status, the kinds it can run, and any workspaces left on it. Its `New join token` button makes another token, and asks first when the machine has joined before, because that drops its connection.
5. On the machine, check what it offers: `primer-runner status`. It prints the machine name, the primer address, and each kind with whether it is available and, when not, why.
6. Create a template on the machine's provider, of a kind the machine offers, and build workspaces from it as on any provider: [workspace templates](workspaces/templates).

### Turn on Kubernetes
1. In the cluster, give the machine a namespace of its own and an account that may work only there. Do not lend it an administrator's account: whoever may use the machine then works with that account's rights.
2. On the machine, set these in `runner.yaml` and start the runner again:

```yaml
kubernetes:
  enabled: true
  kubeconfig: /home/you/.primer-runner/cluster.yaml
  namespace: primer-workspaces
  max_cpu_cores: 2
  max_memory_gb: 4
  max_disk_gb: 20
```

3. `primer-runner status` then shows `kubernetes` as available, or says what is missing.

### Windows machines
1. Python 3.12.4 or newer, and Git for Windows from https://gitforwindows.org; the runner runs a workspace's commands with Git's `sh`, never WSL's bash.
2. The runner's folder and the workspaces `root` must be inside the user's own profile, so that only that user can read the machine's key; the folder must stay a folder of that user.
3. There is no sandbox, so only `privileged` templates run, and only when `local.allow_privileged` is on.
4. A command can then read and change every file that Windows user can, a kubeconfig and the machine's own key included. Turn local workspaces on only when you would let everyone who may use the machine sign in as that user. Use a dedicated Windows user for the machine.
5. Files over 260 characters need the Windows long path setting: set `LongPathsEnabled` (REG_DWORD) to `1` under `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`, then reboot.
6. Deleting a workspace waits up to 5 seconds for a file another program holds open; a file still held leaves the workspace in place.

## Tool calls
### Register the machine
Adds a remote provider by its name alone. The join token and the machine's key live on a separate row, so saving this never touches them. Needs an admin.

```json
{"tool": "workspaces__create_workspace_provider", "arguments": {"entity": {"id": "office-pc", "provider": "remote", "config": {"kind": "remote", "machine_name": "office-pc"}}}}
```

Reference: [`workspaces__create_workspace_provider`](reference/tools/workspaces/create_workspace_provider)

### Read the machine's status
Answers whether the machine is online, what it reports (its runner version, OS and kinds) and whether its key is post-quantum (`post_quantum_key`). A non-remote provider is a `not-found`. Needs an admin.

```json
{"tool": "workspaces__get_remote_machine", "arguments": {"id": "office-pc"}}
```

Reference: [`workspaces__get_remote_machine`](reference/tools/workspaces/get_remote_machine)

### List the providers you may use
Answers each provider's id, kind, label and default image, without its configuration. A remote choice also carries the machine's kinds and whether it is online.

```json
{"tool": "workspaces__list_workspace_provider_choices", "arguments": {}}
```

Reference: [`workspaces__list_workspace_provider_choices`](reference/tools/workspaces/list_workspace_provider_choices)

### Delete the provider
Removes the provider once nothing points at it. Needs an admin.

```json
{"tool": "workspaces__delete_workspace_provider", "arguments": {"id": "office-pc"}}
```

Reference: [`workspaces__delete_workspace_provider`](reference/tools/workspaces/delete_workspace_provider)

## runner.yaml
Every key and its default. The runner reads the file when it starts. A cap has no default: without the key there is no cap. `join` writes the two Docker caps with half the machine's cores and memory.

| Key | Default | What it allows |
| --- | --- | --- |
| `primer_url` | the address you joined | Where primer is. `https://`, or `http://` only for a loopback host (`localhost`, `127.0.0.0/8`, `::1`). |
| `root` | `<folder>/workspaces` | The folder local workspaces are made in. `~` expands. It must not be the runner's own folder or hold it. |
| `max_workspaces` | `20` | How many workspaces the machine runs at once. The twenty-first is refused. |
| `ca_file` | none | A certificate file to trust primer's TLS certificate, for a private certificate authority. |
| `local.enabled` | `true` | Whether local workspaces may run. They still need a working sandbox. |
| `local.allow_privileged` | `false` | Whether `privileged` local templates, which run without the sandbox, may run. |
| `container.enabled` | `true` | Whether Docker workspaces may run. Set it `false` to switch them off; the machine then reports `Switched off by the owner of this machine (container.enabled)`. |
| `container.allowed_mounts` | `[]` | The only host folders a template may mount. Empty means no mount at all. A mount outside one is refused, and so is one that is, holds or lies in the runner's folder or `root`. |
| `container.allowed_images` | `null` | `null` allows any image. A list allows exactly its images, and an empty list allows none. |
| `container.max_cpu_cores` | none; `join` writes half the machine's cores | The cap on each Docker workspace's cores. Without the key there is no cap. With a cap, a template asking for less is kept; a higher ask becomes the cap. |
| `container.max_memory_gb` | none; `join` writes half the machine's memory, in GiB | The cap on each Docker workspace's memory. Same rule as cores. |
| `kubernetes.enabled` | `false` | Whether Kubernetes workspaces may run. Turning it on lends primer the account in the kubeconfig. |
| `kubernetes.kubeconfig` | none | The kubeconfig file to use. Required unless the runner itself runs inside the cluster. On macOS and Linux, with local workspaces on, it must be in your home folder or the runner's folder, because local workspaces can read files elsewhere on the machine. Keep the key and certificate files it names there too. |
| `kubernetes.context` | the file's current one | Which context of that file to use. |
| `kubernetes.namespace` | none | The one namespace workspaces are made in. Required when Kubernetes is on. |
| `kubernetes.image_pull_secrets` | `[]` | Names of pull secrets that exist in the namespace. |
| `kubernetes.default_deny_egress` | `false` | Whether workspaces are cut off from the network by default. |
| `kubernetes.allowed_images` | `null` | As for Docker. |
| `kubernetes.max_cpu_cores`, `kubernetes.max_memory_gb` | none | The caps on each workspace, as for Docker. |
| `kubernetes.max_disk_gb` | none | The cap on each workspace's volume, in GiB. |
| `kubernetes.allow_cluster_options` | `false` | Whether a template may set a service account, tolerations, extra volumes, pod or container security settings, or a GPU resource name of its own. |

A bad line is refused with one message that names the file and the key, never a validation dump. `~` expands in `root`, `ca_file`, `kubernetes.kubeconfig` and every `allowed_mounts` entry.

## Running it at start-up
`primer-runner start` runs in the foreground. To keep it up, run it as a service: it restarts after a crash, and it comes back after a reboot on Linux (with the linger step below) or after a login on macOS. Run the service as the same user who ran `join`: the key and settings are that user's `~/.primer-runner`, and a root service would not find them. The runner exits with code `0` when primer ends it for good (its key removed, another runner took its place, a protocol mismatch) and non-zero on a crash, so the service files below restart it on a failure and not on a clean stop. A plain "always restart" would restart it for ever after a clean stop.

`uv tool install` puts `primer-runner` on your user PATH, usually `~/.local/bin`. Set each file's path to wherever `command -v primer-runner` points on your machine.

A systemd user unit (`~/.config/systemd/user/primer-runner.service`). A user unit starts when that user logs in and stops when they log out, so it does not survive a reboot on its own; `loginctl enable-linger` makes it start at boot instead:

```ini
[Unit]
Description=primer-runner remote workspace machine

[Service]
ExecStart=%h/.local/bin/primer-runner start
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```

The unit does not wait on a network target: the user manager has none, and the runner keeps trying by itself until it reaches primer. Then `loginctl enable-linger`, `systemctl --user daemon-reload` and `systemctl --user enable --now primer-runner`.

A launchd file (`~/Library/LaunchAgents/dev.primer.runner.plist`). A LaunchAgent starts when that user logs in, not when the Mac boots, so the runner comes back on the next login after a reboot:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>dev.primer.runner</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/you/.local/bin/primer-runner</string>
    <string>start</string>
  </array>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <dict>
    <key>SuccessfulExit</key>
    <false/>
  </dict>
</dict>
</plist>
```

Then `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/dev.primer.runner.plist`. `SuccessfulExit` is `false`, so launchd restarts the runner on a crash but not after the clean exit code `0` it uses when primer ended it for good; a plain `KeepAlive` would restart it for ever.

On Windows, a Task Scheduler task that starts at sign-in. Run these four lines in PowerShell as the user who ran `join`, and make sure the path is the one `where.exe primer-runner` prints on your machine (`where` alone is another command in PowerShell):

```powershell
$action = New-ScheduledTaskAction -Execute "$env:USERPROFILE\.local\bin\primer-runner.exe" -Argument "start"
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "primer-runner" -Action $action -Trigger $trigger -Settings $settings
```

The settings matter: without them Windows ends the task after 72 hours, does not start it on battery power, and stops it when the power is unplugged. On a Windows test machine these lines registered the task with those settings, and the task started `primer-runner.exe` when it was run by hand. Not tried there: the start at a real sign-in, and registering the task as a user who is not an administrator.

## When the machine is offline
- A turn that starts while the machine is offline pauses its session instead of failing it, and resumes itself when the machine comes back. The workspace is not lost.
- A turn that loses its machine midway waits for it and then goes on; the session shows `No answer, retrying`. A command that was running is cut off, and the agent is told so. Stop or Cancel ends the wait.
- Deleting a workspace while its machine is offline answers `503 machine-offline` and changes nothing. `forget` drops the workspace row and its sessions anyway and leaves the files on the machine; use it when the machine is gone for good.
- The console shows an offline notice on a workspace whose machine is away.
- The machine reconnects on its own: it retries after 1, 2, 4 and 8 seconds and then every 15, each spread randomly, and starts again at 1 second after a connection that lasted a minute.

## Removing a machine and "forget"
- To disconnect a machine and stop it from connecting: in the console, the machine's panel, `Disconnect this machine`. This removes its key and token and drops its live connection. The machine can join again only with a new token. The provider row stays, so its last seen and report are not lost.
- To remove the provider row itself: move its templates and workspaces off it, then delete it. A delete is refused with `conflict` while a template or workspace still points at it.
- To forget one workspace whose machine is gone: delete it with `forget` (above). The files stay on the machine; delete them there yourself.

## Troubleshooting
The exact messages, and what each means:
- `join takes primer's address and nothing else.` A token was put on the command line. Run `join` again without it; it asks for the token.
- `<folder> already holds a joined machine. Add --again to replace its key.` The folder is already joined. Add `--again` to replace its key.
- `primer did not accept the join token. A token works once, for one hour: create a new one in primer.` The token was used or expired. Make a new one in the console.
- `primer answered <code> to the join. Is <url> primer's address?` The address is not primer. Check the URL.
- `Joined as <name>. Start it with: primer-runner start --folder <folder>` The join worked. Run `start`.
- `primer does not know this machine or its key. Create a join token for it in primer, then run: primer-runner join <primer-url> --again` The machine's key is gone. Make a token and join again with `--again`.
- `Another primer-runner connected with this machine's key, so this one stops. Run only one for each machine. If you did not start the other one, create a new join token in primer: that removes the key.` Two runners share one key. Run one, or make a new token.
- `This machine was disconnected in primer, which removed its key. To connect it again, create a join token, then run: primer-runner join <primer-url> --again` The machine was disconnected in the console. Make a token and join again.
- `primer and this runner speak different versions of the connection. Upgrade the runner with: uv tool upgrade primer-ai` The versions differ. Upgrade the runner.
- `Docker is not running on this machine` The machine reports `container` as not available and this is the reason. Start Docker on the machine.
- `Switched off by the owner of this machine (container.enabled)` `container.enabled` is `false` in `runner.yaml`. Set it `true`.
- `machine '<name>' is offline (last seen <time>)` A workspace was asked for while its machine was offline. Wait for the machine, or forget the workspace.
- `This machine does not allow mounting <path> (container.allowed_mounts)` The template mounts a folder `runner.yaml` does not allow. Add it to `allowed_mounts`, or drop the mount. The runner's own folder and `root` are never allowed, nor a folder that holds one of them, such as the whole home folder.
- `This machine has no working sandbox. Set one up (bubblewrap with user namespaces on Linux, sandbox-exec on macOS), or allow privileged workspaces (local.allow_privileged)` Local workspaces are not offered. On Linux install `bubblewrap`; some distributions also restrict user namespaces. Start the runner again afterwards: it tries the sandbox once, at its start.
- `This machine cannot limit the CPU or memory of a local workspace; remove the sizes (local)` The template or the request sets a size. Remove it, or use a Docker template.
- `This machine cannot run local workspaces: the primer-runtime package cannot be imported` or `The Kubernetes library is not installed on this machine (pip install 'primer-ai[runner]')` The runner was installed without its extra. Install it again with `uv tool install "primer-ai[runner]"`.
- `This machine cannot use its workspaces folder: <error> (root)` or `The workspaces folder must belong to the runner's user and not be writable by others (root)` Local workspaces need a `root` folder that is the runner's user's own. Fix its owner and rights, or name another folder in `root`.
- `kubectl is not installed on this machine` Install `kubectl` where the runner finds it, then start the runner again.
- `The Kubernetes cluster does not answer`, `The cluster did not accept this machine's credentials (kubernetes.kubeconfig)` or `The kubeconfig cannot be used (kubernetes.kubeconfig, kubernetes.context)` The machine cannot work with the cluster. Try the same file on the machine with `kubectl --kubeconfig <file> get pods -n <namespace>`.
- `The cluster does not let this machine's account work in namespace <namespace> (kubernetes.namespace)` The account lacks rights in that namespace. Give it rights there, or name the namespace it may use.
- `This machine does not allow a template that sets <fields> (kubernetes.allow_cluster_options)` The template sets cluster options the owner has not allowed. Remove them, or let the owner allow them.
- `primer-runner needs Python 3.12.4 or newer on Windows; this is <version>. Older releases ignore the folder permissions the join writes, so the machine's key would not be owner-only.` Windows Python is too old. Install Python 3.12.4 or newer.
- `<folder> is outside your user folder. On Windows the runner's folder must be inside <home>, so that only you can read the machine's key.` The join folder is outside the user's profile. Move it inside the profile and join again.
- `Local workspaces need Git for Windows: install it from https://gitforwindows.org, then start the runner again` Git for Windows is missing. Install it, then start the runner again.
- `Git for Windows did not run a command here; repair or reinstall it, then start the runner again` Git for Windows is broken. Repair or reinstall it, then start the runner again.
- `The workspaces folder must be inside your user folder on Windows, so that only you can read it (root)` The `root` folder is outside the user's profile. Move it inside the profile and set `root` again.
- `There is no sandbox on Windows: use a privileged template, and allow privileged workspaces (local.allow_privileged)` Windows has no sandbox. Use a `privileged` template and set `local.allow_privileged` on, or use a Docker or Kubernetes template.
- `This machine does not allow privileged workspaces (local.allow_privileged)` `local.allow_privileged` is `false` in `runner.yaml`. Set it `true`.
- `The workspace's folder is no longer a folder of the runner's user (root)` The workspaces folder is now a junction or not a folder of the runner's user. Restore a folder of the runner's user in its place.
- `The workspace could not be removed completely: <file> could not be deleted; another program may have it open (root)` A file in the workspace is held open by another program. Close the program, then delete the workspace again.
- `This workspace was made elsewhere; set these in runner.yaml as they were (<settings>)` The folder, the cluster or the namespace in `runner.yaml` changed after the workspace was made. Set them back to use or delete the workspace.
- `This machine already has <n> workspaces and allows at most <max> (max_workspaces)` The machine is full. Raise `max_workspaces` or delete a workspace.

## Gotchas
- The join token is shown once and works once. If you lose it, make a new one with the machine's `New join token` button; making one removes the current key and drops the machine's connection, so it stays offline until it joins again with the new token.
- Run only one `primer-runner` per machine. A second one with the same key stops the first.
- A machine that joined with an older `primer-runner` has an older kind of key (`post_quantum_key` is `false`). On the machine run `uv tool upgrade primer-ai` and start the runner again: it replaces the key by itself. After going back to an older primer or runner, the machine has to join again.
- Change `root`, the cluster or the namespace in `runner.yaml` only when the machine has no workspaces of that kind. The runner refuses to touch a workspace that was made elsewhere.
- Local workspaces of one machine share its network. A program that listens on a port there without asking for a password can be reached from another workspace on the machine.
- On macOS a program that detaches itself from the command that started it can keep running after its workspace is stopped or deleted, and after the runner has stopped. It stays in the sandbox, but it keeps the network and can make the workspace's folder again. End it in Activity Monitor or with `kill`. On Linux everything a workspace started ends with it.
- Primer passes a machine's work to the primer process that holds its connection, also when there is only one. Primer can serve HTTPS itself, and then checks that process's certificate: set `PRIMER_TLS_CERT_FILE` and `PRIMER_TLS_KEY_FILE` (PEM, the key without a passphrase) on each, `PRIMER_TLS_CA_FILE` for a private authority, and always `PRIMER_ADVERTISE_URL` to `https://` and a name the certificate carries (its default is an IP address). Restart primer after a certificate is renewed.
- `runner.yaml` is the machine's own file. Primer cannot see or change it, and its policy wins over any template.
- Docker on Windows is not tested yet.

## Related
[workspace providers](workspaces/providers), [workspace templates](workspaces/templates), [create and delete a workspace](workspaces/create-and-delete), [what a workspace is](workspaces/what-a-workspace-is).
