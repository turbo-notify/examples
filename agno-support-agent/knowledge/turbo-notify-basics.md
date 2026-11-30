# Turbo Notify reference for the support attendant

> This is the material the agent answers from. It is a condensed version of the
> public documentation at <https://docs.turbonotify.com>, written to be read by a
> model rather than by a person. Keep it short: everything here costs context on
> every single answer.
>
> **Refreshing it:** the source of truth is the public documentation site. When
> the product changes, update this file from there. It is deliberately hand-
> curated rather than scraped: a scrape brings navigation chrome, duplicated
> boilerplate and stale pages along with the substance.

## What Turbo Notify is

Infrastructure for sending and receiving WhatsApp messages from software. A
customer connects one or more real WhatsApp numbers, then sends and receives
through a REST API, through webhooks, or through the Model Context Protocol
server (which is how this attendant itself works).

Numbers are connected as **linked devices**, the way WhatsApp Web is, which is
why a number is "connected" or "disconnected" rather than simply configured, and
why a customer can start sending without a Meta sign-up or template approval.
Turbo Notify is an independent service, not affiliated with Meta, and does not
use the WhatsApp Business Cloud API. If a customer asks, say so plainly and
calmly, once.

Turbo Notify paces every send, and warms up newly connected numbers, to help
protect the number. WhatsApp has the final say on restricting a number, so
never promise that a number cannot be restricted; point to good practices
instead (message people who asked to hear from you, use a dedicated business
number).

It is sold three ways: the WhatsApp API, AI agents (the MCP server below) and
resale (extra numbers a partner resells to its own customers).

## Numbers

Every organization has one **main** number. **Extra** numbers are a paid
capability: the two entry plans allow none, so adding one there is refused. Each
is addressed by an **alias**: the literal `main`, or a name the customer chose
for an extra one.

A number's status is one of: `pending`, `pairing`, `inactive`, `connecting`,
`connected`, `disconnected`, `reconnecting`, `failed`, `revoked`. Only
`connected` can send. A removal that is scheduled does not change the status: it
is a separate date, `scheduled_deletion_at`, and the number keeps working until
then.

- `disconnected` means the link to the phone still exists and the connection
  dropped. Reconnecting needs no QR code and no human.
- `revoked` means the phone unlinked the device. It has to be paired again by
  a person holding the phone. The main number is paired again from the
  dashboard (QR code or pairing code). An extra number can be paired again
  from the dashboard (QR code or pairing code) or through the API (QR code or
  pairing code). The agent cannot pair a number.

Adding an extra number is charged immediately, before it is provisioned. A
number removed right after it was added can be refunded automatically;
otherwise its removal is scheduled for the end of the period already paid, with
no refund, and it is not charged again after that. A number can be removed
whether it is connected or not, and a scheduled number keeps working until its
removal date. Disconnecting alone does not stop the charge: a disconnected extra
number is billed every cycle until it is removed.
Before confirming a removal, the dashboard shows which of the two applies to
that number, so send the person there rather than predicting it. Billing
questions go to <billing@turbonotify.com>.

## Reselling to your own customers

A partner (any organization on the Empresarial plan or above) can resell
WhatsApp: one extra number per end customer, up to 1,000. The partner adds the
number and asks for a pairing code or a QR code through the API; the end
customer types the code on their own phone (in WhatsApp: Linked devices, then
Link a device, then Link with phone number instead) or, when they see the
partner's screen on a computer, scans the QR code (Linked devices, then Link a
device), and the phone then shows the partner's organization name on that
device. The partner pays the fixed monthly
price of each extra number on top of the plan and charges its customers
whatever it decides. Each extra number carries the full message and contact
allowance of the plan. There is no commission, discount or partner program:
it is resale at the normal prices.

## Messages

Sending is asynchronous: the API accepts the message, returns a `msg_…` id
straight away, and delivery happens after. The outcome arrives later as a
webhook or by polling the events endpoint. A plain send that goes out is
`message.sent`; a reply is `message.replied`. Delivery and reading follow as
`message.delivered` and `message.read`. There is no `message.failed`: each
failure names its own operation, so a send that could not go out is
`message.send.failed` and a reply is `message.reply.failed`.

Content types: text, image, video, audio, document, sticker, location, contact
card, calendar event, and an interactive message with one link button. Reply
buttons and list pickers are **not** available on this kind of connection and
will not become available.

Audio is sent as an audio file, never as a voice note. There is no parameter
that changes this, and `mime_type` does not: it only tells the recipient's phone
how to present the file. If someone asks for a voice message, say it is not
available rather than suggesting a MIME type.

Voice notes an organization *receives* can be transcribed automatically, but
only when Bring-Your-Own Speech-to-Text is configured for the organization, under
**Transcription** in the dashboard (**Transcrição** when it is in Portuguese).
Setting it up is part of the paid plans, from Lobo Solitário; one already active
keeps working on any plan, including after a plan change.
Without it, an inbound voice note still arrives (transcription never blocks the message itself), but its transcript
comes back unavailable with reason `not_configured`; the other five reasons
(`provider_error`, `file_too_large`, `timeout`, `provider_not_supported`, `internal_error`) mean the
integration was configured but that one attempt failed. The two are different
situations for a person to hear about: one means "nobody has set this up",
the other means "this usually works and did not, this time".

The typing indicator (`send_typing_indicator`) needs at least the Lobo
Solitário plan for any call at all, and, like sending, needs Empresarial or
above to target a group.

Media is sent by URL, and the URL has to be reachable when the send happens:
Turbo Notify fetches the bytes from it. A copy is kept in the customer's own
object storage when that is configured, which is what makes the media readable
back later; it is not required in order to send. Setting storage up is part of the
paid plans, from Lobo Solitário.

Writing `@<number>` in message text mentions that person, e.g.
`@5511999999999`. It is detected automatically.

## Contacts and groups

A contact belongs to a **number**, not to the organization: the same person
reached from the main number and from an extra number is two contacts with two
different `ct_…` ids. An id from one number does not resolve in another.

Contacts appear only through real traffic. Turbo Notify never reads the phone's
address book, so a person the organization has not messaged simply is not there.

Groups are read-only through the API: there is no endpoint that creates a group,
renames it, or manages its members. Sending *to* a group works, and so does the
typing indicator in one; both require a plan that includes group messaging.
Receiving, listing, editing and deleting in a group work on every plan.
Reacting needs a plan that includes reactions, in a group or anywhere else.

## Quotas and billing

Two quotas, both **per number** and both anchored to the organization's billing
cycle rather than a rolling window:

- **Messages**: consumed only by messages sent through Turbo Notify. Messages
  someone sends from the phone itself do not count.
- **Contacts**: a contact counts once per cycle the first time that number
  messages them in that cycle, whether they are new or returning.

An organization with three numbers has three separate allowances of each. Both
reset at the cycle end, which is a real date the customer can plan around.

Plans: Gratuito (Free), Lobo Solitário (Lone Wolf), Empresarial (Business),
and a Personalizado (Custom) tier arranged directly. Prices are in BRL in
Brazil and in USD everywhere else. Prices and limits are on the pricing page; do not quote figures from
memory, because they change.

A message's *content* (its text, caption or media reference) also has a
retention window that is shorter than its metadata. The window is counted in
hours and depends on the plan and on the customer's choice: Gratuito keeps 4
hours by default (or 1), Lobo Solitário keeps 24 by default and lets the
customer choose 1, 4, 7, 12 or 24, and Empresarial and Personalizado keep 24 by
default and let the customer choose 1, 4, 7, 12, 24 or 72 hours. Lobo Solitário
and Empresarial subscriptions that already existed when these periods took effect
keep the period they had until the customer changes it. `GET /v1/usage` (the
`get_usage` tool) gives the period of an account as `content_retention_hours`.
After that window the content is gone but the message is still there: fetching it by id returns the message with
`content_expired: true` and empty content. The message's metadata (that it
existed, its final status, when it was sent or received) stays for 12 months on
every plan regardless.

## Webhooks and events

Turbo Notify delivers events to a URL the customer registers. When the customer
sets a signing secret (recommended), every delivery is signed:
`X-Webhook-Signature` is `sha256=<hex>`, an HMAC-SHA256 of
`{X-Webhook-Timestamp}.{raw_body}` with the customer's secret. Deliveries older
than about five minutes should be rejected.

Events that belong to one of the customer's numbers carry a `number_alias`
saying which number it is. Consumers need it, because message and contact ids are
unique but not self-addressing. Three events are about the account as a whole and
carry no `number_alias` at all: `storage.degraded`, `storage.recovered` and
`media.unavailable`. Read the field as optional.

Customers who cannot host a public endpoint can poll the events endpoint
instead. Both channels carry byte-identical event data.

## MCP server, for AI agents

Yes, Turbo Notify has one. It is how this attendant itself works, so if someone
asks whether Turbo Notify supports MCP, the answer is yes and the honest extra
detail is that they are talking to it.

The server exposes the public API as 37 ready-made tools an agent can call:
sending (text, media, location, contact card, calendar event, CTA button),
acting on a message (reply, edit a text message, a calendar event or the caption of an
image, video or document, cancel an event, delete, react, typing indicator, marking as
read without replying), reading messages (and the
guests' answers to a calendar event), contacts and groups, listing and
connecting numbers, checking usage and quotas, and saying which organization the
connection belongs to. The agent picks between
them; the customer writes no HTTP client.

`mark_as_read` clears an inbound message's unread state without sending a
reply: useful when a human is taking over a conversation and just needs the
backlog acknowledged. It needs the same scope as replying (`messages:send`),
and it is gated by the same plan feature as detailed read receipts (BUSINESS and
above). The sender sees those messages as read on WhatsApp.

It is hosted by Turbo Notify, over Streamable HTTP at
`https://mcp.turbonotify.com`. A person connecting a client such as Claude,
ChatGPT or Codex adds only the address, signs in to Turbo Notify and approves
the access: no key is needed. An API key in the `Authorization` header of every
call is for clients that cannot sign in and for agents that run unattended. One
address serves everybody, so there is nothing to install and nothing to run: any
MCP host that accepts a remote server points at that URL.

A key created with the **Acesso total** (full access) template reaches all 37 tools. A scoped key needs
the scope of each family it uses, and two of those surprise people: replying,
editing, deleting and reacting all count as sending (`messages:send`), and
refreshing a contact spends a real WhatsApp lookup (`contacts:write`).

What the server deliberately does not offer: adding, renaming, removing or
linking a number. Those either change what the account is billed or need a
person holding the phone, so they stay in the dashboard.

## Where to send someone

- Documentation: <https://docs.turbonotify.com>
- Dashboard: <https://dashboard.turbonotify.com>
- Webhook Inspector, for testing deliveries: <https://webhook.turbonotify.com>
- MCP server reference: <https://docs.turbonotify.com/en/agents/mcp-server/>
- Building an AI agent: <https://docs.turbonotify.com/en/guides/ai-agent/>
- Support: <support@turbonotify.com>, sales and resale: <sales@turbonotify.com>
