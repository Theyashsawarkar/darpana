# Changelog

## Unreleased

- **Calls, redesigned (C1)**: the history on the left by day (Today, Yesterday, the weekday), with a search (a name or digits, any words), a sort (newest, oldest, name, longest) and chips (all, missed with its count, incoming, outgoing); a row picks the person and its green button calls back. On the right, the person: their number, Call and Message (their conversation), this week's calls, the last one, how many missed, and every call with them. The keypad opens on `i` (or "Dial a number") in their place; what's typed there also finds people.
- Fixed: the scrollbar covered the last button of a row (Calls' call back, Log's Undo) when hovered. Every list keeps a gutter for it now.
- Fixed: Files opened straight from `ekatva window files` (or before the phone was known to be online) stayed on *Loading…*; it loads as soon as the phone is there.
- **Jyoti's card shows the mandala** (Home): the bar's diya ringed by petals (none lit, two rings, three), the same drawing as ekatva's phone tile (`assets/jyoti/mandala-*.svg`, from ekatva's `scripts/jyoti-art.mjs`). The card's tint, label and chosen level take the diya's colours, sky and kesari (`@jyoti-akhanda`, `@jyoti-nanda`).
- **Apps** (`Space g a`): the Vayu apps that talk through ekatva. This laptop's (running or not, each one's methods and events with why it wants them and how risky they are), a switch per paired phone for whether it may reach that app (it sets ekatva's `apps` and `app:<id>` grants, and takes only the app's own off), **Unlink**, the program that linked it, and the phone's own apps (the ones linked in ekatva on the phone). What waits for an answer is at the top: an app **asking to link** (Accept or Refuse; once accepted it is linked for good and your phones may use it), and a **route** (an app or agent wanting to use another app: Allow always, Just this once, Refuse; a high-risk one is asked every time). Every answer asks once more. Routes allowed and apps refused can be taken back. Needs ekatva's `apps.watch` and the calls beside it.
- The demo service has made-up apps (nāda running and reachable, Echo not running) and ekatva's current capabilities.
- **Jyoti's flame** (Home): the flame alone, in three layers with flying sparks: at dusk for Śānta (its colour drained to lilacs), blue for Akhaṇḍa, bright red for Nandādīpa. Vectors, drawn at the size shown, so it's sharp; the same flame as ekatva's phone app (`assets/jyoti/`, written by ekatva's `scripts/jyoti-art.mjs`). The card's soft glow became a flat tint.
- The demo service takes Jyoti's level from `DEMO_JYOTI` (off, on, high), for screenshots.
- **From anywhere**, on Devices: whether phones can reach this laptop from any network through ekatva's tunnel, coloured by what it means (green Open, yellow Opening, red Off when `cloudflared` isn't installed), with the tunnel's address. Needs ekatva's `admin.link.watch`.
- **Connect a phone** (was Pair a phone, `Space a p`): the same QR code pairs a new phone and reconnects a paired one, from any network; it is redrawn by itself when the tunnel's address changes while it's shown. Connected phones say *same Wi-Fi* or *through the tunnel*.

## v0.1.0 -- 2026-11-17

- **Darpaṇa** (दर्पण, the mirror): the name (it was ekatva-vyom), its logo (a hand mirror) and its verse (Kaṭha Upaniṣad 2.3.5), on its screen (Devices), README and website. `vyom darpana`; config `[plugin.darpana]`.
- A website with screenshots, taken from `scripts/demo-service.py`: a stand-in for ekatva's service with a made-up phone, people, messages, calls and files.
- Files: a video's icon is the camera facing right, as on every Vayu call.
- A WhatsApp (or other app's) call shows in the call banner too: "On a WhatsApp call" (or video call), and Hang up ends it with the app's own button.
- **Files, redone.** Cards with a coloured tile for each kind (folders, images, video, audio, documents, archives, apps), the name, size and date; the path at the top is clickable anywhere along it (the Up button is gone; Esc still goes up).
- **Sending files has its own picker, inside the popup** (no system dialog): this laptop's places (Home, Downloads, Documents, Pictures…), its folders, tick the files, one Send with their count and size. Dropping files on the page still sends them.
- **Search in Messages and Calls**, by name or number (any part of it, e.g. the last digits): a box above each list, or `Space s`.
- **One box, not two, in every text box**: focus lights the box's own border (with Vyom's matching fix).
- A call row says it calls back wherever you click it (a green call badge on every row). Overview is now **Home**.
- **Caffeine is now Jyoti** (ज्योति, the flame), as everywhere in ekatva: its levels are **Śānta** (शान्त, at rest), **Akhaṇḍa** (अखण्ड, the unbroken flame) and **Nandādīpa** (नन्दादीप, the lamp kept burning day and night). The Overview tile shows each lit level's lamp, a plain line drawing in its colour: the diya unlit (lilac-grey) for Śānta, the diya (blue) for Akhaṇḍa, the samai (ember) for Nandādīpa, drawn at exactly its size times the screen's scale. As on the phone, the lamp is the tile's focus (120 px at the top right), with the name and a one-line description beneath it. Keys: `Space j s` / `j a` / `j n` (were `Space c …`); colours `@jyoti-akhanda` / `@jyoti-nanda`. Old log entries still show with its icon.
- **Fixed: the popup could grow wider than the screen** (a long message or file name widened it, and everything slid off). Its size is fixed now; long text is cut with "…".
- **Fixed: the cursor jumped back every 3 seconds** (each poll rebuilt the lists, and the control you'd moved to with j / k with them). Lists are redrawn only when what they show changed: no flicker either.
- **Fixed: "ekatva is off" never showed.** With the service off, a banner says so, with a Turn it on button (`[plugin.ekatva] turn_on`, default `systemctl --user start ekatva.service`).
- Opens with nothing selected: a stray Enter does nothing (it used to land on caffeine's Off), and j starts at Ring. The cursor ring shows on every control; buttons that can't work right now (the phone isn't linked) look it.
- The phone gone, a permission off, the service restarting mid-call: said in the footer in plain words, never a traceback; the client reconnects by itself.
- The overview loads the last messages and calls by itself (at most every 5 minutes: each read is in the phone's log), and says why a list is empty (loading, not connected, ekatva off, nothing yet).
- The lamp says when the phone hasn't allowed light and dark ("Laptop only").
- Files: tap a file to save it to ~/Downloads; "Send a file" steps aside for the file picker (the popup holds the keyboard) and comes back; failed sends and saves say which file and why, and leave nothing half-written.
- Opening on a place (`vyom ekatva calls`) moves the tab bar to it too.
- Devices: the phone's own notifications permission is named for what it does ("Send its notifications here").

- First version: ekatva's laptop window as a Vyom popup (Overview, Messages, Calls, Files, Log, Devices), replacing the Electron window. Opens instantly; talks to ekatva's service over its socket with a small tRPC client (standard library only).
