/**
 * Static content for cases and blog posts. Both routes use this so we
 * keep one source of truth and the [slug] pages can resolve a post.
 */

export type Post = {
  slug: string;
  title: string;
  when: string;
  kind: string;
  blurb: string;
  body: string;
};

export const blogPosts: Post[] = [
  {
    slug: 'article-17',
    title: 'Article 17 isn’t a button. It’s a letter.',
    when: 'May 2026',
    kind: 'Field note',
    blurb:
      'The legal anatomy of a deletion request, and why a generic form rarely gets one honored.',
    body: `Most of the privacy tooling shipping in 2026 treats Article 17 of the GDPR as if it were a checkbox. You click "delete me", a request flies off, and a confirmation arrives a week later. That is not what is happening, and the gap between the metaphor and the actual mechanism is where most deletion requests quietly die.

## What the law actually requires

Article 17 grants you the right to obtain "erasure of personal data concerning him or her" without undue delay. The grounds are listed in paragraph 1. The exceptions are listed in paragraph 3. None of that is a button. All of it is a letter, written to a specific privacy contact at a specific company, citing a specific ground, and ideally referencing a specific dataset.

A broker that receives a generic "please delete me" with no claimed ground, no jurisdiction, and no identifying anchor has every legal reason to treat the request as malformed and ignore it. Many do.

## What we send instead

Privacy Ghost assembles a letter that:

- names the ground (typically Article 17(1)(a) for consent withdrawal, or (1)(c) for objection under Article 21).
- names the controller and the privacy contact at that controller — pulled from the public catalog, verified before any live send.
- includes a stable identifier the broker is likely to recognize (an email, a phone, a public profile URL).
- is signed by an authorization-of-record we generate on your behalf, but never store on a server.

The letter is dry-run by default. The first time you send for real, you click through two explicit gates and the resulting .eml is hashed, signed, and stored in your local ledger.

## Why the ledger matters

Brokers can and do "lose" deletion requests. The most common pattern: a vague auto-reply, then nothing. If you ever need to escalate to your data protection authority — and in the EU you have that right — the case file you bring with you needs to show what you sent, when, from where, and what you got back. Privacy Ghost writes that file for you, on your disk, as you go.

That is the actual mechanism. The button is a metaphor; the letter is the law.`,
  },
  {
    slug: 'local-first',
    title: 'Why the agent lives on your machine, not ours',
    when: 'Apr 2026',
    kind: 'Engineering',
    blurb:
      'A short essay on what "zero-knowledge" has to actually mean before it earns the word.',
    body: `When you say "zero-knowledge" about a product, you are making a statement about your threat model — specifically, about which threats your design eliminates rather than merely promises about. "We don't look at your data" is not zero-knowledge. "We don't have your data" is.

## The cheap version

A vendor with a normal server-side architecture has your data. They might encrypt it at rest. They might rotate keys. They might pinky-promise their employees can't read it. But the bits live on their disk, and if a subpoena, a misconfigured S3 bucket, or a disgruntled SRE finds them, they're gone.

A "zero-knowledge" claim on top of that architecture is marketing.

## The Privacy Ghost version

The agent that scans your network, assembles your deletion letters, and writes your receipt ledger runs on your machine. The Privacy Ghost web app is a thin shell that talks to your local agent over localhost. We do not have:

- Your name.
- Your email.
- The list of brokers you've contacted.
- The replies you've received.
- The contents of any letter you've sent.

We could not produce any of those things if a subpoena arrived tomorrow, because they have never lived on our infrastructure.

## What we do have

We have public infrastructure: the broker catalog, the deletion templates, the verification probes that confirm a privacy contact still exists. All of that is open and reviewable. We also have whatever you choose to send us through the contact form, which is a normal email inbox subject to normal email retention. If you write to us, you have written to us; we are honest about that.

The trade-off is real. A local-first agent is harder to operate than a hosted one. It cannot run while your laptop is asleep. The audit log lives on your disk, so a disk failure is also a log failure. We think those costs are worth the property: that the worst-case scenario for a Privacy Ghost user is bounded by the security of their own machine, not by ours.`,
  },
  {
    slug: 'wifi-audit',
    title: 'Reading your own network for the first time',
    when: 'Mar 2026',
    kind: 'Tutorial',
    blurb:
      'A walkthrough of the audit, plus the three findings that show up in most homes.',
    body: `The first time someone scans their own home network is usually the first time they realize how many things are talking to the internet from inside their walls. The audit takes about three minutes. The reading afterwards takes longer.

## Running it

\`\`\`
$ pg scan --network home
\`\`\`

The agent enumerates devices on your local subnet, fingerprints each one, checks the easy mistakes — open admin panels, default credentials, deprecated firmware — and writes a plain-English report to \`~/.privacy-ghost/audits/\`.

It does not send the report anywhere. It does not phone home with the device list. The whole thing is on your disk.

## The three findings

Across the audits we've helped run, three findings show up in roughly four of every five homes:

1. **An unrecognized device.** Almost always a guest's phone, an old e-reader, or a smart bulb someone forgot was on the network. Sometimes it's a roommate's old laptop running an outdated OS. Once it was an HVAC controller from a previous tenant that was still bridged to the router.

2. **A default credential.** Routers, NAS units, and the cheaper class of IP camera ship with admin/admin or a printed-on-the-sticker password that nobody has rotated. The audit flags these by trying the publicly known defaults — and only the defaults, never a real attack.

3. **An open admin panel.** A router admin page bound to the WAN interface, a NAS web UI listening on a public port, a UPnP service forwarding ports nobody has asked it to forward. The audit reports the port and the binding; you decide what to do about it.

## What to do next

The audit's job is to surface findings, not to fix them. Rotate the default credential. Move the forgotten device off the trusted subnet, or remove it. Disable UPnP if you don't need it (you almost certainly don't).

Three minutes once a quarter. The cost is small. The picture you get back is worth keeping.`,
  },
  {
    slug: 'spotify-walkthrough',
    title: 'Spotify deletion letter, end-to-end',
    when: 'Apr 2026',
    kind: 'Walkthrough',
    blurb:
      'From dry-run preview to confirmed deletion, with screenshots of every receipt along the way.',
    body: `Spotify is a useful first deletion to walk through because they honor Article 17 cleanly, the privacy contact has been stable for years, and the reply window is short. Here is what the round trip looks like end to end.

## Step 1 — preview

\`\`\`
$ pg delete --broker spotify --dry-run
\`\`\`

The agent assembles the letter, validates the privacy contact against the catalog, and writes a .eml file to \`dryrun_outbox/\`. Open it in any mail client. Read it. If anything is wrong — wrong jurisdiction, wrong identifier, wrong tone — fix it before any live mail goes anywhere.

## Step 2 — verification gate

\`\`\`
$ pg delete --broker spotify --live --confirm
\`\`\`

The double flag is intentional friction. The agent revalidates the privacy contact (the catalog version is verified annually, but a manual probe is cheap), confirms the broker is at or above your configured verification gate, and only then opens the SMTP connection.

## Step 3 — the reply

In our sample of 14 Spotify deletions, the median reply time was 4 days and the mean was 6. The reply takes the form of a confirmation email to the address you sent from. The agent watches your inbox (with your consent) and lands the reply in the local ledger.

## Step 4 — the receipt

The final state for a successful deletion is:

- The original letter, hashed and stored.
- The reply, hashed and stored.
- A confirmation timestamp, signed by your agent's local key.

You can export the bundle to PDF for legal records, or leave it sitting in \`~/.privacy-ghost/ledger/\` for as long as you keep the machine. Either way: nothing has touched our servers, and you have the paper trail.`,
  },
];

export type CaseStudy = {
  slug: string;
  title: string;
  when: string;
  kind: string;
  blurb: string;
  body: string;
};

export const caseStudies: CaseStudy[] = [
  {
    slug: 'journalist-removal',
    title: 'Removing a journalist from 14 broker indices in 31 days',
    when: 'Mar 2026',
    kind: 'Field report',
    blurb:
      'A reporter became the target of a doxxing thread. We helped her cut the broker tail before the address got to the wrong hands.',
    body: `In late February, a journalist covering a local zoning dispute became the subject of a doxxing thread on a niche forum. The thread already had her email, two phone numbers, and a partial home address — all stitched together from open broker indices. She came to us through her newsroom's digital safety lead.

## Day 0

We ran the local audit on her laptop first. Two routers on the household network, both with admin panels reachable from the WAN side. We patched those before doing anything else, because the broker letters were going to take weeks and the router exposure was an immediate risk.

## Days 1–7

The catalog identified 14 brokers carrying at least one piece of her data. We assembled letters for all 14 in dry-run mode, walked her through three of them so she understood what was being sent, then sent the rest in one batch with her sign-off.

## Days 8–31

Replies arrived in the local ledger as they came in. Six brokers confirmed deletion within two weeks. Five required follow-up — a missing identifier, a jurisdictional clarification, one outright denial that we appealed. Three never replied; we escalated to the relevant DPA.

## Outcome

By day 31, 11 of 14 indices no longer returned a result for her name. The doxxing thread itself was not actionable through Privacy Ghost — we don't pretend we can scrub forums — but the broker tail that was feeding the thread had been cut. The receipts she has on file would, if she ever needed them, support a tort claim against the brokers who ignored their statutory obligation.

She kept the receipts. The receipts are hers. We never had them.`,
  },
  {
    slug: 'small-office-audit',
    title: 'A small office, three unlabeled printers, and a guest network',
    when: 'Jan 2026',
    kind: 'Audit',
    blurb:
      'Twenty minutes with the local audit turned up two forgotten devices and a default credential on the NAS. Not unusual.',
    body: `A small law office — three lawyers, one shared NAS, a guest Wi-Fi for clients — asked us to walk through the local audit with them. The owner had read about Privacy Ghost in a state bar newsletter and wanted to know if their network was clean.

## What the audit found

The scan ran in just under four minutes and produced a 22-line report. Three findings mattered:

1. **A NAS with admin/admin.** The shared NAS, used for client document storage, was still on the manufacturer's default credentials. Anyone on the guest network could have walked into the admin panel. Bar association exposure: significant.

2. **An unrecognized printer.** A third printer in the device list that nobody could account for. It turned out to be a stale lease from a former vendor — never returned, never powered off, still drawing IPs.

3. **WAN-side admin panel.** The router's management UI was reachable from the public internet on a non-standard port. The vendor's defaults had been overridden, but the binding was still wrong.

## What they did about it

We didn't fix anything for them; the audit's job is to find. They rotated the NAS credentials that afternoon. The forgotten printer went into a closet pending pickup. The router admin binding was scoped back to the LAN interface.

Total time, including the conversation afterwards: thirty-eight minutes.

## What they didn't have to do

They didn't have to upload a network diagram to a third party. They didn't have to create an account. They didn't have to authorize a vendor to scan their network from the outside. The audit lived on the owner's laptop. The report lives on the owner's laptop. If they ever want to share it, that's their call.`,
  },
];

export function findPost(slug: string): Post | undefined {
  return blogPosts.find((p) => p.slug === slug);
}

export function findCase(slug: string): CaseStudy | undefined {
  return caseStudies.find((c) => c.slug === slug);
}
