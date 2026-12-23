# Creator mail relay (2026-12-03)

`catlovers@`, `doglovers@` and `studio@appplanetusa.com` (Spark Studios sender; 2026-12-23) are cPanel "pipe" forwarders to `/home1/thrypjmy/mail-relay/relay.php`.
Plain forwarders lost mail: Gmail silently drops forwarded mail from senders with strict DMARC (Joseph's tests from a Titan
address never arrived). The relay re-sends each email to the owner inbox **from the creator address** ("Name via Cat Lovers"),
with the original sender as Reply-To and a new Message-ID (so even a test from the owner's own Gmail shows up). The server
DKIM-signs it.

- Owner inbox: `~/mail-relay/to.txt` on the server only (mode 600). Never put it in this repo.
- Log: `~/mail-relay/relay.log` (time, address, sender name).
- Deploy: `cp_save /home1/thrypjmy/mail-relay relay.php tools/mail-relay/relay.php`, then chmod 755 (cPanel API2 Fileman fileop).
- New creator: `source tools/cpanel/cpanel.sh; cp_forwarder <name>` (standing rule). Add a display name to `$names` in relay.php.
- zuri@, darius@, elena@, solomon@ are still plain forwarders (their platform mail arrives fine); switch them with
  `cp_forwarder <name>` and then delete the plain forwarder if mail goes missing.
- The catlovers@ Bluehost mailbox (made earlier the same day) also keeps a copy. It's limited to 100 MB; delete it or empty it if it fills.
