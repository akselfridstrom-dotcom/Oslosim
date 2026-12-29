# Google Play

Texts to paste into Play Console, the answers it asks for, and what to do in which order. The e-mail address and the ID are not kept here: the project is public.

## Order

1. **Account.** A personal account at [play.google.com/console](https://play.google.com/console/signup), 25 dollars once. It asks for an ID, and for an Android phone with the Play Console app. The legal name, the country and the developer e-mail are shown in the store, so use an e-mail address made for this.
2. **Create app.** Name `Oslo Simulator`, Norwegian (`nb-NO`), game, free.
3. **The signing key, before the first release to anyone.** Give Google the key we already use: Release → App integrity → App signing → Change key → provide a copy. Play Console gives the command that encrypts it. If Google makes a new key, those who have the app from GitHub cannot update it from Play, and lose what they have saved when they install again.
4. **The package.** Raise `versionCode` in `app/build.gradle`, then `gradle bundleRelease`. It is `app/build/outputs/bundle/release/app-release.aab`.
5. **Fill in** the store listing and App content from the texts below.
6. **Closed test.** At least 12 people, in the test for at least 14 days without a break. Each needs a Google account and an Android phone. Ask a few more than 12, since anyone who leaves starts again.
7. **Apply for production.** Google asks what the testers said and what was changed, so write it down along the way. The answer usually comes within seven days.

Keep `versionCode` higher than the last one on GitHub too, so that either can update the other.

## Pictures

- **Icon:** `icons/512.png`
- **Feature graphic:** `play/feature.jpg`, 1024 × 500
- **Phone screenshots:** `play/nb/` for Norsk and `play/en/` for English, seven of each, 1080 × 1920, in the order of their numbers

They are taken from the game itself, in full quality and without contact with the servers, so no real player is in them. Take them again when the start page or the buttons change much.

## What players share

Google asks for rules, reporting and blocking when players share something that others see ([user-generated content](https://support.google.com/googleplay/android-developer/answer/9876937)). All are in `rules.js`, `race.js` and `build.js`:

- **Rules:** nothing is shared before the player has pressed "I accept the rules". They can be read again under "Rules" on the start page
- **Blocking:** "Hide players" on the start page, "Hide player" on an invitation, and "Hide this house" at a house. It is kept on the device. A hidden player can still see the one who hid them
- **Reporting:** a house is reported in the builder. A name is reported on GitHub, which needs an account there. Google may want this inside the app

## Store listing

### Norsk

**Navn** (30): Oslo Simulator

**Kort beskrivelse** (80):

> Hele Oslo i lommen. Gå, sykle, kjør og ta trikken, eller bygg ditt eget hus.

**Full beskrivelse** (4000):

> Hele Oslo i riktig målestokk, med gater, bakker og bygg.
>
> Gå, sykle eller kjør dit du vil. Ta trikken, T-banen, bussen eller båten mellom holdeplassene. Kjør kappløp gjennom byen mot dine egne og andres tider, eller prøv de små spillene.
>
> Bygg ditt eget hus: velg et hus i byen, tegn det slik du vil ha det, og vis det til alle.
>
> • Hele byen ligger i appen, så du kan spille uten nett
> • Ingen reklame og ingen kjøp
> • Du trenger ingen konto for å spille
>
> Innlogging brukes bare til å vise huset ditt til andre og til å sende bilder av bygg.
>
> Kart: © OpenStreetMap-bidragsytere og © Kartverket. Dette er et spill, ikke et kart å finne fram etter, og det er ikke laget av Oslo kommune eller Ruter.

### English

**Name** (30): Oslo Simulator

**Short description** (80):

> All of Oslo in your pocket. Walk, cycle, drive, ride the tram or build a house.

**Full description** (4000):

> All of Oslo at its real size, with streets, hills and buildings.
>
> Walk, cycle or drive wherever you like. Take the tram, the metro, the bus or the boat between the stops. Race through the city against your own times and those of others, or try the small games.
>
> Build your own house: pick a house in the city, draw it the way you want it, and show it to everyone.
>
> • The whole city is in the app, so you can play without a network
> • No ads and nothing to buy
> • You need no account to play
>
> Log-in is only for showing your house to others and for sending photos of buildings.
>
> Maps: © OpenStreetMap contributors and © Kartverket. This is a game, not a map to find your way by, and it is not made by the City of Oslo or Ruter.

## App content

| Question | Answer |
|---|---|
| Privacy policy | `https://oslosim.no/privacy.html` |
| Delete account URL | `https://oslosim.no/delete.html` |
| Ads | No |
| App access | All of the game works without a login. Log-in with Google is only for showing a house and sending a photo of a building, and any Google account works |
| Target age | 13 and over. Younger ages bring in Google's rules for families, and sharing with others must then be looked at again |
| Government, finance, health, news | No |
| Content rating | Answer from the game as it is. Players can share what they build and a name of their own (yes). They cannot send each other messages (no). The real position is not shown to other players (no). No purchases |

## Data safety

What `privacy.html` says, in the form Google asks for. Change both together. Data is encrypted on the way, and players can ask for it to be deleted. Nothing is sold or used for ads.

| Google's type | What it is | Must it be given? | Used for |
|---|---|---|---|
| Personal info: User IDs | the player name, a hash of the account ID and of the random key | no | app functionality, account management |
| Personal info: Address | the address searched for in the builder. It goes to Kartverket's search, and we do not store it | no | app functionality |
| Location: Precise | where a photo of a building was taken | no | app functionality |
| Photos | photos of buildings. Deleted when read, and after 30 minutes at the latest | no | app functionality |
| App activity: Other user-generated content | shared houses | no | app functionality |
| App activity: Other actions | shared results and routes | no | app functionality |

Play Console explains what counts as collecting and as sharing. Read it when filling this in; the table is our reading of it, not Google's answer.

## Notes for the review

> The game needs no account. Type any name on the start page and press the yellow button to play. The rules for sharing come up the first time; "Play without sharing" works too.
>
> "Hide players" on the start page hides another player, and a shared house has "Hide this house". Houses are reported in the builder.
>
> The app shows the game in a web view, and all of it is in the package. It fetches changed game files (HTML, JavaScript and map data) from our own site, oslosim.no, over HTTPS, each checked against its checksum. It never downloads native code.
