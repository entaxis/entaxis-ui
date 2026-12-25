// The tests run in a network namespace of their own (task writers:browser). Chromium drops each running request with
// net::ERR_NETWORK_CHANGED when a link of the machine comes or goes, as each container that starts elsewhere on it makes one,
// and a page whose app.js is dropped stands there without its runtime. A new namespace holds the loopback link alone, and that
// link is down. WebRTC asks no server from a machine without another link, so the namespace gets one that leads nowhere: its
// address is one of those for documents (RFC 5737), and it stands before the first browser starts.
import {execFileSync} from "node:child_process"
import {networkInterfaces} from "node:os"

const ip = (...args) => execFileSync("ip", args, {stdio: "inherit"})

export default function network() {
  if (Object.values(networkInterfaces()).flat().some(address => address.internal)) return
  ip("link", "set", "lo", "up")
  ip("link", "add", "quiet0", "type", "dummy")
  // Without this the link gets an IPv6 address while the first tests run, which is such a change too.
  ip("link", "set", "quiet0", "addrgenmode", "none")
  ip("address", "add", "192.0.2.1/24", "dev", "quiet0")
  ip("link", "set", "quiet0", "up")
}
