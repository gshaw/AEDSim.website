---
title: AED Sim Developer Log
---

These are my unedited notes I've kept while creating the latest version of AED Sim. They contain spelling mistakes and grammar errors. I'm posting them to help give people an idea of what goes into to building apps as the process for non-developers is quite opaque.

## 2026: version 4

These entries were written up afterwards from the commit history.

Dec 22

- [x] The AED speaks and shows 18 languages. The prompts are worded from published AED manuals, using the wording two or more makers share, instead of translating my English.
- [x] No native speaker has checked any of it. There is no way I'm getting native speakers for 17 languages, so they ship as drafts and the app asks. After the second rescue in a language it asks once if the AED sounds right, and Settings has Suggest a Better Translation. A fix is an email the app fills in. Still no server and nothing collected.
- [x] The Japanese voice read "AED" as some other word. It gets the letters spelled out by sound now.
- [x] Decided against a Mac app. The remote works well and I'm not convinced a Mac app is needed. An instructor stands beside the manikin, so the remote belongs on a phone, and an iPhone or iPad can already show the AED on a projector.
- [x] Dropped the idea of "motion detected" using the phone's own sensors. The remote's Patient Moved does the job on purpose. A sensor could go off by accident.
- [x] App Store description and release notes in 18 languages
- [x] Renamed the $4.99 purchase from Buy AED Sim to Support AED Sim. The app is free now and AED Sim is its name, so buying it was confusing. Also says up front that it was made by a former paramedic.
- [x] New App Store screenshots and demo movie in every language. One layout, captions translated, and the labels come from the app's own strings.
- [x] New aedsim.com for version 4. Light and dark, 18 languages, and the metronome on the page actually plays.

Dec 21

- [x] Compared the phone's own voice against recorded voices from a text to speech service, every prompt in 18 languages. The phone's plain default voice sounds more like an AED. No recordings.
- [x] The AED picks the best voice installed for its language each time the app comes to the front, so a better voice downloaded in Settings speaks from the next prompt.
- [x] Collected what real AEDs say in 17 languages from their published manuals, at least two makers for each.
- [x] Settings lines up with Analyze and Power lines up with Shock on every device. The iPad turns sideways.
- [x] That change made the layout feel a bit lopsided on my iPhone. All the spare space landed under the panel. Fixed the same day.
- [x] Removed the Xcode Cloud setup. It was never turned on for the app so it triggered nothing.

Dec 19

- [x] Scanning the AED's code with the Camera opened the app but didn't pair. The Camera hands the link over in a way the app wasn't listening for.
- [x] Pair with one tap. Open the Instructor Remote page on the AED and the other phone lists it by name. Every AED gets a made up two word name like Blue Heron, so you can tell them apart in a room full of them. The Camera scan still works.
- [x] Considered a typed code, a server to do the pairing and a scanner inside the app. A server needs internet and would hold the keys. When in doubt, leave it out.

Dec 17

- [x] Instructor Remote. A second iPhone runs the AED while you teach: pads on and off, patient moved, Shock or No Shock for the next analysis, CPR coaching, skip to analysis, pause, restart and power off. The list comes from what the remotes of real AED trainers do.
- [x] The two phones talk to each other directly. No internet and no shared Wi-Fi needed. The link is encrypted with a key only that AED has, so a student's phone can't drive it.
- [x] Pairing is one scan. The AED shows a code, the iPhone's Camera scans it, and the app opens as that AED's remote. That is why the code points at aedsim.com/remote.
- [x] With a remote connected the AED waits at Attach Pads until the instructor taps Pads On.
- [x] The first 3 classes with the remote are free, then it asks you to buy it. The AED itself never locks, and if the app can't tell what you own it doesn't lock the remote either.
- [x] Shorter purchase IDs. The old ones still had iDefibrillate in them. Nobody had bought either yet so nothing lost.

Dec 16

- [x] Looked at two bigger redesigns of the AED and rejected both. Keeping the original look, with one change I like: the display is dark when the AED is off and the backlight fades up at power on.
- [x] Long words take another line before they shrink. German and Greek don't fit where English does.
- [x] The AED follows the phone's text size, and is drawn larger on an iPad.
- [x] Asks for an App Store rating after the third completed rescue, once per version.
- [x] Version 4 will be free, with two one-time purchases and no subscription. The simulator and every language stay free. Free is for reach. The lock is on the remote, never on the AED.
- [x] A badge under the AED and a buy sheet. The badge is the only ask to buy. Everyone who paid for the app before never sees it.
- [x] Settings is one screen. Custom prompts, the voice picker, the About screen and yesterday's welcome sheet are gone. Fewer settings and strings to carry into every language. One Language row picks what the AED says and the best voice for it.
- [x] The self-test always runs. Real AEDs test themselves at every power on and it takes about two seconds.
- [x] Blue and Silver backgrounds
- [x] Picked the 18 languages, all ones iOS has a voice for.
- [x] Machine translated French, German and Greek for testing. Greek is the long word and non-Latin test.

Dec 15

- [x] Cut custom sounds, metronomes and backgrounds loaded from Files.
- [x] Regrouped Settings. Load Defaults asks before replacing your prompts.
- [x] Scenario rows read Analysis 1 to 6 with Shock or No Shock, and say what happens after the sixth.
- [x] Fixed the broken Settings sheet, and the app runs on the Mac again.
- [x] Bumped the version to 4.0.0. TestFlight won't take new builds for a version that is already released.
- [x] TestFlight builds are made by hand now, for me only.
- [x] Self-test at power on, as real AEDs do. The lights come on in turn, a chirp, then Unit OK.
- [x] Restart the haptic engine after the system resets it. Likely why a shock sometimes didn't vibrate.
- [x] Welcome sheet on a fresh install, and a voice picker that recommends the better voices.

Nov 21

- [x] Ran out of GitHub Actions minutes, so the lint checks moved to my Mac mini too.

Nov 17

- [x] The tests run on every push, on my Mac mini.

Aug 28

- [x] Merged the last of the cleanup.

Aug 24

- [x] Rewrote how the app holds its state. This also fixes the Mac crash from 2023, since every sheet now gets what it needs from above.
- [x] One timer that can be cancelled, so a stale timer can never fire into the next state.
- [x] Found the real bug behind a hack from 2023. The old code rebuilt the speech synthesizer every time it stopped talking, with a WTF comment beside it. It was reacting to "finished" messages for speech it had already given up on.
- [x] The AED is now a pure function: a state and an event go in, the next state and a list of effects come out. Before, state changes only ran while the main screen was showing.
- [x] First tests. 18 of them, including a full rescue in each mode.
- [x] One type per file, previews of every AED state, and the lint warnings from 47 down to zero.

Aug 23

- [x] First commits in three years.
- [x] Same tooling as my other apps: pinned tools, a formatter, a linter, a spell checker and CI.
- [x] iOS 18 and later
- [x] Dev builds show their branch and commit in the About screen.
- [x] Privacy manifest: no tracking and no data collected.
- [x] Wrote down the architecture, the localization plan and how to test it before changing anything big.

## 2023: version 3

Jun 8

- [x] 3.0.0 version released 🥰🎉 (need to fix some typos in the App Store description 🤦‍♂️)
- [x] Website updated

Jun 7

- [x] Update app website screenshots
- [x] Create raw footage for demo movie
- [x] Edit demo movie
- [x] Update app description
- [x] Add all info to App Store
- [x] Submit for release
- [x] Fixed accessibility issues I noticed with Voice Over.

Jun 6

- [x] Renamed to AED Sim because an app no longer for sale on the App Store is squatting on AED Simulator. Figured since I’m using aedsim.com for the domain might as well rename the project as that. Hopefully SEO built up carries forward.
- [x] Fixed issues with languages and initial launch so that US English users get US English and Commonwealth English users get UK English. Seems a bit silly to sweat about this stuff but I only speak English so doing everything I can to get the app ready for localization with languages I can read.
- [x] WWDC is on this week and all the amazing tech is distracting from actually getting AED Sim from launching.

Jun 5

- [x] Localize all strings, remove all unused strings
- [x] Remove all but en and en-GB languages
- [x] Submit test flight build
- [x] Considered associating .aedsim files with app so that they can be shared and then opened but decided this is getting too complicated.
- [x] Investigate Cloud Kit for documents support but decided against it as I was going down a rabbit hole I didn't need to go at this time.

Jun 4

- [x] Vibrate on shock (even when device in silent mode)
- [x] Don’t loop on pushAnalyze or pushShock if interval is zero
- [x] Profiles are saved and restored from Profiles directory
- [x] Improved support for multiple profiles without adding complexity if only one is used (which will likely be the majority of all users)
- [x] Profile has a languageCode “en”

Jun 3

- [x] Fix app icon color profile. Seems like Pixelmalator assigned something other than sRGB which made it duller and different than the current version. Using the sRGB profile fixed this.
- [x] Added support for iOS 15 and above. Was previously targeting 16+ but realized I wasn’t using much that was introduced in 16. Investigated supporting iOS 14 but a lot more significant changes would be needed. But the % of devices still on that OS doesn’t make sense. 1-5% depending on where you look.
- [x] Remove sheet close buttons on all views except the root Settings View. Since the built in views from pickers don’t allow for them it started to feel completely random why some screen had this shortcut and others didn’t. Until I get a definitive answer on when to include them I’ll keep it off. When in doubt, leave it out.
- [x] Improve layout on smaller devices like my trusty old iPhone SE (1st edition)
- [x] Allow optional speech on state state. Default prompts don’t speak at this state but some devices might want to put some initial instructions, like, “Ensure 911 has been notified”.

Jun 2

- [x] Initial test flight build submitted and approved.

Jun 1

- [x] Add button to open app documents folder
- [x] Make AED state strings accessible from any language so that English speaking users will be able to operate the AED in another language.
- [x] Load other languages into current profile
- [x] Allow selecting any voice
- [x] Remove cloth background, doesn’t make sense

May 30

- [x] Rename Start state name
- [x] Improve Settings button
- [x] Improve layout for dynamic type at accessibility sizes
- [x] Improve mode names
- [x] Correctly hide status bar
- [x] Decide that “en” shall be US English since it’s the biggest marker for apps and the version of English I use while programming.
- [x] Localize all strings in the app (good comments are still needed)
- [x] Localize en-GB strings
- [x] Auto translated Japanese, Chinese, and Hebrew (RTL) for testing. Results were great.

May 28 - 29

- [x] Use MP4 Apple Lossless for all audio files
- [x] Display doesn’t animate when turning on/off
- [x] Play sound effects correctly
- [x] Move all logic back to code and delete unneeded files
- [x] Fix metronome not playing
- [x] Add ability to loop sounds
- [x] Fix sound not playing when in silent mode
- [x] Advanced settings editor
- [x] Custom sound effects picker
- [x] Save advanced settings in user defaults
- [x] Add Close/Done buttons to all sheets
- [x] Custom background images picker

May 27

- [x] Noticed that aedsim.com was available so I snagged it and setup the site on CloudFlare pages.
- [x] Updated gshaw.ca to point to aedsim.com. https://favicon.io is wonderful

May 2023

AED Sim started way back in 2010 when I was working as paramedic for BC Ambulance Service and volunteering as a fire fighter.

I was frustrated when teaching CPR to other members of the fire department about the lack of AED trainers because of their costs. These devices look like AEDs but are essentially toys yet they cost hudreds of dollars.

At this time I jsut received an iPhone 3GS and realized I could create simulator on the phone that would get most of the benefit of training without almost none of the cost.

The app launched as iDefibrillate using the trendy at the time "i" prefix. The name hasn't aged well so when it was time to do a much needed update I've renamed the app as the more practical AED Sim.

Sometime in 2010

- [x] Intial version released on the App Store!
