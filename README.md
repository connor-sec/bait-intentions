# Bait Intentions

A USB Rubber Ducky payload for running honest USB drop tests (baiting).

Maintained by [@connor-sec](https://github.com/connor-sec).

<p align="center">
    <img src="bait-intentions-logo.jpg" alt="Bait Intentions" width="400">
</p>


Place a few of these around the office. Someone picks one up, plugs it in, and instead of getting pwned they land on your security awareness training signup page — with a note to the IT helpdesk drafted and ready to send. That's it — it types a URL and drafts an email. No shells, no persistence, no exfil.

> **⚠️ Authorized use only.** Run this only against an organization that has agreed to it in writing, with a defined scope. See [Before you use this](#before-you-use-this).

> **The `inject.bin` in the [releases](https://github.com/connor-sec/bait-intentions/releases) is a sample.** It has the `example.com` placeholder addresses compiled in and types for a US keyboard. You cannot edit it. Before a real test you will need to make a few small changes to `payload.txt`: your signup link, your helpdesk address and message, and possibly the timings for your computers. Then generate your own `inject.bin`. [Setup](#setup) goes through it.

## What actually happens
Someone plugs in the drive. With the default timings it takes about five seconds on Windows and eight on a Mac, plus the time to type the two links:

1. The Ducky figures out whether it's on Windows or macOS and waits only as long as that machine needs to be ready for keystrokes.
2. It opens the default browser to your training portal's signup page. The person signs up themselves, unless you turn on the optional form block.
3. It drops a pre-filled email to your helpdesk into their mail client. On Windows the `mailto:` link opens from the Run dialog. On macOS Command-L reuses the open tab's address bar, and the `mailto:` is typed there. The browser stays open on both.
4. It leaves that email sitting there, composed but unsent, for the person to read and send themselves.

Step 4 is deliberate, and we'll come back to it.

## Setup

You need a [USB Rubber Ducky (Mk II)](https://shop.hak5.org/products/usb-rubber-ducky) and [PayloadStudio](https://payloadstudio.hak5.org) or [PayloadStudioPro](https://payloadstudio.hak5.org/pro/).

1. Open `payload.txt` in PayloadStudio.
2. Find the line that reads `EXTENSION PASSIVE_WINDOWS_DETECT`, retype it, and accept the autocomplete. This pulls in the official extension body, which is about forty lines that don't belong in version control. **The payload won't work without this step.**
3. Edit the three things at the top of the file (below).
4. Check your links with `python check_payload.py`. It catches spaces, bad `%` codes and links that are too long for the Run box. (This needs Python 3. You can skip it if you check them by eye.)
5. Hit Generate Payload, drop the resulting `inject.bin` on the root of the MicroSD card.

One card does both operating systems. There's no separate Windows build and Mac build — the OS check happens at runtime, inside the one binary.

### The three things you need to change
Everything you'll want to touch is at the top of the file under a big `EDIT THESE THREE THINGS` banner.

**Your training portal.** Point `#SIGNUP_URL` at your own signup page.

**Your helpdesk address and message.** Change `helpdesk@example.com` and edit the subject and body text. This one has rules, because it's a `mailto:` URI being typed into a launcher:

- Spaces have to be written as `%20`. A literal space will split the argument and the whole thing falls apart.
- Use `%0A` for a line break.
- Commas, periods and exclamation marks are fine as-is.
- Stay under 250 characters in total. The Windows Run box cuts off longer text. The default is 153.
- Keep it short. Every character in that line is a keystroke the Ducky physically types, so a chatty email is a slow payload.

**Timings.** `#BROWSER_WAIT` and `#MAIL_WAIT` are almost the entire runtime. Tune them down until things break on your slowest machine, then back off a little. Macs generally need more than Windows here. `#UI_WAIT` (default 300ms) is the pause for the Run dialog or Spotlight to take focus before the URL is typed; shorter than that and the first characters go to the previous window. On macOS the URL is then typed, held for 300ms, and confirmed with Enter, so Spotlight can resolve it as a link instead of firing a web search. The Windows Run dialog executes the string as typed, so that extra pause is not there.

### Optional: filling in the form
The payload can also press keys on the signup page. This is off. The keys go to whatever window is in front, so on a slow page Enter can press a button somewhere else. A link that already carries what your portal needs is safer.

If you do want it, remove the `REM` from each line of the form block in `payload.txt` and change the keys to match your portal. The sample is one Tab, two Down arrows, then Enter. Test it on every browser you expect. On stock macOS that Tab may never land on the control you meant; see Known limits.

## Why it's fast

Keystroke injection payloads traditionally open with `DELAY 3000` — three seconds of dead air, because the Ducky can type faster than a freshly-plugged-in machine can listen, and three seconds is the number that works nearly everywhere.

This one doesn't guess. When a host finishes setting up a USB keyboard, it pushes lock-key LED state back to that keyboard. Hak5's `PASSIVE_WINDOWS_DETECT` extension watches for that signal and moves on the instant it arrives, which on a warm Windows box is around 25 milliseconds instead of 3000. It also tells us which OS we're on as a free side effect, which is where the cross-platform branching comes from.

A few smaller things:

- One launch instead of two. Typing the URL straight into the Run dialog or Spotlight beats opening a browser and then navigating.
- A pre-filled `mailto:` beats driving the mail client's UI. Tabbing between compose fields is exactly where these payloads break.
- The email body is deliberately terse. Trimming a polite greeting and sign-off cut 142 bytes off the compiled binary.
- `Optimize DELAY encoding` is worth enabling in PayloadStudio's compiler settings. `Always use new DELAY encoding` is not — it made our binary bigger.

Compiles to about 1 KB.

## Tested machines

The default timings came from one setup, so results from other machines help everyone. None have been recorded here yet.

| Payload version | OS version | Browser | Mail client | Keyboard layout | `UI_WAIT` | `BROWSER_WAIT` | `MAIL_WAIT` | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | |

To add a row, run it on a machine you own or are allowed to test, note the shortest timings that worked three times in a row, and open a pull request. Rows for failures are just as useful. Leave out company names, real addresses and portal links.

## Known limits

- **macOS doesn't get the fast start.** A Mac doesn't send the lock-key signal back to the keyboard, so there the payload waits the full three seconds.
- **It enumerates as an Apple keyboard.** That stops macOS from opening its Keyboard Setup Assistant on top of everything. Windows accepts it as a normal keyboard. Tell whoever watches your USB logs before the test, so they know what they are seeing.
- **Windows and macOS only.** `PASSIVE_WINDOWS_DETECT` sets `$_OS` to `WINDOWS` or `NOT_WINDOWS` and nothing else. The other branch assumes macOS and sends `COMMAND` shortcuts. A Linux or ChromeOS host is `NOT_WINDOWS`, so it receives those macOS keystrokes and the payload misfires.
- **It types blind.** If someone clicks or types while it runs, keys can land in another window. On macOS the email link is typed into whatever is in front, so give `#BROWSER_WAIT` enough time for your slowest Mac.
- **It types for a US keyboard layout.** On other layouts characters such as `:`, `/` and `@` can come out wrong. Pick the matching layout in PayloadStudio before you generate. Caps Lock swaps upper and lower case, so use a signup link that works either way.
- **The optional form block can do nothing on stock macOS.** Keyboard navigation is off by default (System Settings > Keyboard), and so is Full Keyboard Access (System Settings > Accessibility > Keyboard). With both off, Safari's Tab order is text fields and pop-up menus; buttons and other controls are skipped. Chrome on macOS tabs through form controls without the system switch. Test on the browser your fleet actually uses.
- **It doesn't press Send.** The send shortcut differs by mail client, and firing the wrong key combination into the wrong app is a good way to do something you didn't intend. Three options are commented at the bottom of the payload — uncomment one once you know what your fleet runs.
- **Timings are a starting point, not a truth.** Every number in the config block came from one setup. Test on the oldest, slowest machine in the building before you scatter anything.

Leaving the email unsent may be the better design regardless. Someone reading a pre-written "I plugged in a USB drive I found" email and clicking Send themselves is a sharper lesson than a message that quietly vanishes.

## Before you use this

Only run drop tests against an organization that has authorized you to do so, in writing, with a defined scope. Get that sorted before the drives hit the carpet. There is a [one-page authorization and debrief template](docs/authorization-and-debrief.md) to start from.

Give some thought to how the results get used, too. A drop test measures how easy it is for a normal person to be curious at work — it doesn't tell you anything about who's careless. Handing management a list of names is a good way to make sure nobody ever reports the next thing they plug in. Report the rate, not the roster.

## Credits

Built on DuckyScript 3.0. The readiness detection is Hak5's own [`PASSIVE_WINDOWS_DETECT`](https://github.com/hak5/usbrubberducky-payloads/tree/master/payloads/extensions) extension — worth reading [their writeup](https://shop.hak5.org/blogs/usb-rubber-ducky/detect-ready) on why the three-second delay was never really necessary.

## License

The payload and documentation here are MIT licensed — see [LICENSE](LICENSE).

That covers this repository's own work only. DuckyScript and USB Rubber Ducky are Hak5 LLC intellectual property under the [Hak5 license](https://hak5.org/license), and the official payload repository is all-rights-reserved. This is why the extension is referenced by name in step 2 of Setup rather than pasted into `payload.txt` — the body isn't ours to redistribute, and you pull it from your own licensed PayloadStudio at build time. Please keep it that way if you fork this.

Full breakdown in [NOTICE](NOTICE). Not affiliated with Hak5.
