# Environmental audio

The [SideQuest BS Audio Source docs](https://altvr.app/docs/components/audio) distinguish a 2D bed from a positional source. For an isolated test, set spatial blend to 1 on a waterfall loop at the emitter and verify level and falloff across the approach and far boundary. Keep a distinct ambience bed rather than duplicating the same stereo loop at every emitter. Compare with and without the layer on Quest; confirm loops join cleanly and import settings, active voice count and memory are measured before scaling. No extra audio plugin needed for the native path. Supported in current public docs; locked SDK/export and Quest behavior not yet tested.

- [Nox_Sound 637082](https://freesound.org/people/Nox_Sound/sounds/637082/): ~30 s stereo WAV, 24-bit, listed 8.2 MB; page description and technical sample-rate metadata disagree. Determine actual sample rate from the original header. Creator page marks CC0. Primary loop candidate; retain stereo original and qualify any spatialized derivative separately.
- [Nox_Sound 511078](https://freesound.org/people/Nox_Sound/sounds/511078/): ~29.25 s, listed 8.0 MB, creator page marks CC0. Alternate candidate; original header and seam not inspected.
- [bruce965 404010](https://freesound.org/people/bruce965/sounds/404010/): 10 s, listed 1.3 MB, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); if acquired/distributed, retain source, artist, license and indicate modifications. Prefer the CC0 options first.

All three are no-cost candidates; source/license verified on creator pages, original bytes not yet acquired. Next: retrieve the authorized original download (not the hosted preview) and verify file metadata, then keep originals and provenance together in Environmental Audio. Texture/geometry metrics do not apply.

## Original mono waterfall WAVs available for import

| Recording | Author / license | Verified WAV header | Original size |
| --- | --- | --- | --- |
| [Small Cascade](https://bigsoundbank.com/small-cascade-s0507.html) ([WAV](https://bigsoundbank.com/UPLOAD/bwf-en/0507.wav)) | Joseph Sardin; CC0, $0 | 28.491 s, mono PCM, 48 kHz, 16-bit | 2,736,234 bytes |
| [Small waterfall #2](https://bigsoundbank.com/small-waterfall-2-s0219.html) ([WAV](https://bigsoundbank.com/UPLOAD/bwf-en/0219.wav)) | gamin; CC0, $0 | 45.012 s, mono PCM, 44.1 kHz, 16-bit | 3,971,130 bytes |

Sources explicitly permit redistribution and adaptation without required attribution. Unmodified WAVs archived in Asset Library / 04 — Environmental Audio; the Drive hashes match the downloaded originals. For the scratch world, place one native spatial emitter at the impact point. Audition the candidates at the pool edge and lounge, set a falloff that leaves conversation intelligible, and verify seamless looping with a separately trimmed derivative. Compare Decompress on Load versus compressed playback on Android to balance memory and decode cost; the original-file sizes are not Unity runtime memory. Geometry/texture requirements: none. Pinned SDK import, Quest spatial playback and listening fit are not tested. Earlier Freesound candidates remain source/license verified only.

**Pinned SDK scope:** the installed 4.0.46 component has spatial blend and looping fields. Its inventory-object policy lists Unity AudioSource at Balanced and BS Audio Source at Full Trust; the avatar policy does too. That does not establish the permissions of a scene-native Audio Source inside a world. Start with a scene-native emitter, then verify it as an ordinary visitor. Do not package the loop as an inventory item or elevate permissions just to make it play.

## Day/night bed candidates

- Day: [Selva Amazonas Insectos y Aves 12m](https://freesound.org/people/missteik/sounds/259510/), missteik; source licenses CC0 ($0). Listed MP3: 4:48.036, stereo, 48 kHz, 128 kbps, 4.4 MB. Midday birds, insects and wind per the recordist. Start with a quiet, non-positional bed.
- Night: [Tropical Ambience Night Ecuador](https://freesound.org/people/pmoss2/sounds/516157/), pmoss2; source licenses CC0 ($0). Listed WAV: 76.9 s, mono, 48 kHz, 24-bit, 10.6 MB. Recordist describes a farm near jungle and a river, not pristine forest. Check the existing waterfall mix for masking before using it.

The original bytes, loop points, fit, and runtime memory are unverified; no archive or import. CC0 permits redistribution and adaptation; attribution optional. Neither has geometry or textures or needs a third-party Unity package. Prefer one audible bed at a time plus the separate spatial waterfall. Compare short crossfades and a single-bed switch on the target client, including a visitor joining mid-cycle.

## Approved source queue triage

| Source | Terms checked | Original listing | Next action |
| --- | --- | --- | --- |
| [Rainforest Mata Atlântica](https://freesound.org/people/Fenodyrie/sounds/673163/) | CC0, $0; Fenodyrie; no required attribution | Stereo 24-bit WAV at 48 kHz, 5:15.875, 86.8 MB | First approved daytime choice to audition. Keep original separate from a shorter loop derivative. |
| [Rainforest Morning Chorus](https://freesound.org/people/digifishmusic/sounds/57608/) | CC BY 4.0, $0; digifishmusic; credit, license and changes required | Stereo 16-bit WAV at 44.1 kHz, 2:33.099, 25.8 MB | Secondary day option if original download is available. |
| [Daytime Tropical Forest](https://freesound.org/people/tim.kahn/sounds/813632/) | CC BY 4.0, $0; Tim Kahn; same credit requirements | Stereo 24-bit FLAC at 48 kHz, 77:33.970, 748.7 MB | Defer bulk download; the shorter approved candidates are enough for the pilot. |
| [Night Woods](https://pixabay.com/sound-effects/nature-night-woods-7012/) | $0, linked Pixabay Content License, not CC0 | Original format and bytes not verified | Review exact terms before separately distributing or archiving an original. Prefer the verified CC0 Ecuador recording if its original is obtainable. |

All audio sizes above are publisher metadata, not decoded Unity memory; no originals from this table were archived and no import or headset playback verified. Two direct-download night recordings from BigSoundBank were rejected for the pilot: the source descriptions disclose far-off highway noise (#0555) or winter road ambience (#0621). Avoid downloading them simply to fill the library.

## Ready for audition: a small daytime fallback

[Walk in the rainforest](https://commons.wikimedia.org/wiki/File:Walk_in_the_rainforest.ogg), by ezwa, is a field recording from Guadeloupe. The source records the author's public-domain dedication, $0. The 460,110-byte Commons upload decodes as mono Vorbis at 44.1 kHz and lasts 30.511 s. It is the original file in the Commons archive, not the upstream PDSounds MP3. Unmodified Ogg and provenance are archived in Asset Library / 04 — Environmental Audio and SHA-256 verified.

Use as a temporary low-volume background bed while finding a preferred longer recording. Check for footsteps, obvious repetition and clashes with waterfall or conversation before approval. Test whether the pinned Unity import accepts the Ogg container; if needed decode the audio stream once to a separate PCM WAV for editing, preserving the archived source. As mono float PCM, the decoded sample data would be about 5.13 MiB before engine overhead, not 460 KB. No third-party Unity dependency, geometry, texture or headset test.

## Quest audio trial: load type and player volume

[Creator performance guidance](https://altvr.app/docs/reference/performance) flags clips over **10 seconds** using PCM or **Decompress On Load**. A compressed file on Drive can still expand in memory after Unity imports it. For the archived mono Guadeloupe bed and one mono waterfall loop, set the Android test imports to **Vorbis / Compressed In Memory**, instead of shipping uncompressed clips. A short-time A/B against Decompress On Load can isolate effects of decode cost on a busy pass. Compare the same scene and path, inspect audio memory, DSP/CPU and active voices where observable, listen for loop seams, and test one bed plus one emitter before adding any crossfade. Both are $0 original-license-verified options with no third-party Unity dependency, geometry or textures. These are settings to qualify, not measured savings.

Put ambience and waterfall on **scene-authored** Audio Sources and keep these under objects without `music` in the name. The [current mixer guide](https://altvr.app/docs/components/audio?id=volume-and-mixers) says a scene source on or directly under a music-named object follows Music Volume; other scene sources follow Gameplay Volume. It also says a source added by script after world load isn't routed through those player volume controls. Verify that a regular Quest visitor can independently lower Gameplay Volume while still hearing conversation and that the distant waterfall fades. Set 2D blend for the bed and full spatial blend for the emitter. Installed SDK export and device behavior remain to be verified.

**Ecuador original availability:** The [recordist's page](https://freesound.org/people/pmoss2/sounds/516157/) exposes an exact original WAV download control labeled “Login to download”; preview MP3/Ogg URLs are different bytes. Original still not acquired. Do not archive the previews as originals or treat an anonymous response as a verified WAV. Try a properly authorized Freesound session if already available; meanwhile use the verified daytime bed for the import/mixer trial and keep the preferred nighttime bed pending.
 
## Archived dry crackle candidate for the campfire

[Big Branching Fire #3](https://bigsoundbank.com/big-branching-fire-3-s0989.html), Joseph Sardin, $0 CC0. The unmodified [publisher WAV](https://bigsoundbank.com/UPLOAD/bwf-en/0989.wav) is 12,291,362 bytes and decoded successfully: **128.023 s, mono, 48 kHz, 16-bit PCM**. Native mono is suitable for trial as one spatial emitter; the large branch fire recording is not automatically a good match for a quiet firepit. Audition a representative section at seat height, trim and crossfade a separate loop if it fits, and compare an Android Vorbis/Compressed In Memory import against a silent baseline. Keep the original intact. No third-party Unity package, geometry or textures. Quest playback, seam, character and costs are not verified. Source WAV and provenance checksums matched after upload to 04 — Environmental Audio.

## Small nighttime stopgap: separate insects from the tropical soundscape

[Crickets by dklon](https://opengameart.org/content/crickets) is $0, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Credit dklon and link source/license; identify any edit in distributed copies. The creator's only [listed download](https://opengameart.org/sites/default/files/crickets_0.mp3) is a 445,797-byte stereo MP3, 44.1 kHz, 18.547 s. Original uploaded MP3 decoded cleanly and the server checksum matched; archive includes attribution. The creator describes a wild insect-only recording but does not identify species or location. It's a **temp nocturnal layer**, not evidence of tropical biodiversity or an authentic tropical bed.

For the first day/night audio test, use one quiet 2D native scene source and audition for a discernible seam or repetitive chirp before using a loop. If shortening/crossfading, label the edited derivative and retain the original. At stereo float PCM it would be about 6.2 MiB before overhead, not 446 KB; use the retained compressed Android settings first and check ordinary-visitor volume. No Unity plugin, geometry or texture dependency. Builder/import, runtime cost and listening fit remain unmeasured.

Do not substitute [Smoky Jungle Frog XC979851](https://xeno-canto.org/979851) or the [Natural Sounds Field Recording Archive](https://archive.org/details/NaturalSoundsFieldRecordingArchive) as redistributable drop-ins: their published noncommercial terms don't match the reusable game-asset brief, and the frog file also bars derivatives. The preferred original Ecuador WAV stays pending a legitimate download session. No binary from those rejected alternatives was archived.

## Night wildlife: a real wetland chorus for the first nighttime audition

[ElemePodcast's Night Chorus of Frogs and Toads in Niger Delta](https://commons.wikimedia.org/wiki/File:Night_Chorus_of_Frogs_and_Toads_in_Niger_Delta.ogg) is $0 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Commercial use and adaptations are permitted; credit the recording title and ElemePodcast, link the source/license, and indicate changes. The [original Ogg](https://upload.wikimedia.org/wikipedia/commons/6/60/Night_Chorus_of_Frogs_and_Toads_in_Niger_Delta.ogg) decoded successfully: **398,482 bytes, Vorbis stereo, 48 kHz, 26.389 s**. Original and provenance are checksum-verified in 04 — Environmental Audio. It is a tropical **wetland** recording from Nigeria, not evidence of Neotropical biodiversity. For a region-specific soundtrack leave the Ecuador original as the preferred pending source; the wetland recording is an option for a fictional setting or functional tests.

Audition one quiet 2D native scene emitter first, not a copy at each tree. Compare against the insect-only track on the same dusk-to-night route; avoid stacking both in the first test. If the raw seam is obvious, keep the original and make a separate trimmed/crossfaded edit with attribution and change notice. Test late-join night initialization (no daylight bleed), normal game volume and waterfall intelligibility before adding an isolated 3D frog accent. Fully decoded stereo float PCM is about **9.66 MiB** before overhead; the original file size is not its loaded cost. Test Android Vorbis Compressed In Memory alongside the existing native scene/mixer path, no third-party Unity dependency, geometry or textures. Loop quality, headset playback and runtime timing are still untested.

Independent same-region leads: [Félix Blume's French Guiana rainforest recording](https://freesound.org/people/felix.blume/sounds/868736/) is CC0 and location-documented but the listed stereo download is ~199 MB and requires login; [tisbance's Martinique recording](https://freesound.org/people/tisbance/sounds/393646/) is CC0 and smaller (~16.4 MB), but includes surf and also requires login. Neither original was archived or treated as a verified Unity import.
