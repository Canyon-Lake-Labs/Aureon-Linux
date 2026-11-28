# Aureon CDN and update servers

Aureon publishes two independent update paths plus a Canyon Lake Labs CDN:

| Server | URL | Role |
|---|---|---|
| GitHub Pages | `https://canyon-lake-labs.github.io/software` | Primary signed APT archive |
| Canyon Lake Labs CDN | `https://aureon-cdn.canyonlakelabs.com/archive` | Self-hosted signed mirror through Cloudflare Tunnel |
| jsDelivr | `https://cdn.jsdelivr.net/gh/Canyon-Lake-Labs/software@gh-pages` | Third fallback |

All three serve the same `InRelease`/`Release` metadata signed by the Aureon
archive key. APT tries the URIs in the order written in
`/etc/archive/sources.list.d/aureon.sources`.

## CDN origin

`scripts/cdn-server.py` is a read-only static origin bound to
`127.0.0.1:8088`. It serves:

- `/archive/` — the signed APT archive (the `publish/repo` worktree)
- `/iso/` — release ISO images from `out/`
- `/` — a small status page

Range requests are supported, so ISO downloads are resumable. The Cloudflare
Tunnel terminates TLS; the origin never listens publicly.

Run it on the publisher machine:

```bash
sudo mkdir -p /mnt/cll-storage/aureon/cdn
ln -sfn /mnt/cll-storage/aureon/publish/repo /mnt/cll-storage/aureon/cdn/repo
ln -sfn /mnt/cll-storage/aureon/out /mnt/cll-storage/aureon/cdn/iso
python3 scripts/cdn-server.py
```

The tunnel ingress maps:

```yaml
- hostname: aureon-cdn.canyonlakelabs.com
  service: http://127.0.0.1:8088
```

The hostname is a Cloudflare CNAME to tunnel
`9e62c5ed-b9be-4a10-a07f-039be70161f4`. Do not expose the origin port.

## Updating the CDN

The CDN serves the existing `publish/repo` worktree directly. After publishing a
new signed repository, no copy is needed; symlink resolution is live.

```bash
git -C /mnt/cll-storage/aureon/publish/repo pull --ff-only
curl -fsS https://aureon-cdn.canyonlakelabs.com/archive/dists/stable/InRelease
```

ISO URLs:

```text
https://aureon-cdn.canyonlakelabs.com/iso/aureon-linux-1.2.2-aurora-amd64.iso
```

## Health checks

```bash
curl -I https://aureon-cdn.canyonlakelabs.com/archive/dists/stable/InRelease
curl -I https://aureon-cdn.canyonlakelabs.com/iso/aureon-linux-1.2.2-aurora-amd64.iso
curl -H 'Range: bytes=0-1023' -o /dev/null -w '%{http_code}\n' \
  https://aureon-cdn.canyonlakelabs.com/iso/aureon-linux-1.2.2-aurora-amd64.iso
```

The CDN is a convenience mirror, not a replacement for the signed GitHub
archive. If the publisher machine or tunnel is offline, APT continues with the
other configured URIs.
