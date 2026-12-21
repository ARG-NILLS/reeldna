# Sponsored segment and motion review

Start from one claim the viewer can verify. Keep the story, the reconstruction and the advertisement distinct. Store a date and a primary source or reporting reference with the script. Do not imply the sponsor designed a featured third-party product. Keep the disclosure visible across the ad.

## Design to the measured voice

1. Choose the lead action and the supporting layer for each beat. Use the [LottieFiles motion design principles](https://github.com/LottieFiles/motion-design-skill) as a starting point. Animate the reading order. Keep the background quiet during the payoff.
2. Use the project frame rate. Let entrances slow into place. Start exits gently and accelerate away. Offset supporting lines enough to guide the eye without delaying comprehension.
3. In a GSAP project, build a paused timeline. Seek with `timeline.seek(frame / fps, true)`. Compare forward playback and random seeks at the same indices. For baked footage, use absolute indices.
4. Put the action on screen after the question. Keep the brand, offer and action together through the final read. A drawn button has no link. Configure a real destination separately on the publishing platform.
5. Check captions against dry audio with [voice QA](voice-qa.md). Test the actual output at phone size, including the end of the last syllable.

## Worked timing at 30 fps

In EN FIN. the break starts at frame 690 and ends just before frame 900. These numbers belong to the measured narration. For new copy, move the anchors to match the takes.

| Absolute frames, end excluded | Visual decision |
|---|---|
| 690–771 | Hold the disclosure and reveal the question in three lines, four frames apart. |
| 771–801 | Bring in the action over ten frames and keep it visible. |
| 801–810 | Retire the question. |
| 810–843 | Introduce the brand without moving the action. |
| 843–852 | Reveal the service alongside the spoken phrase. |
| 852–900 | Keep the final lockup still for 1.6 seconds. |

## Compare without overclaiming

For an outro comparison, retain the full audio stream and the same decoded opening frames whenever possible. Verify both files and disclose any changed elements. In the EN FIN. comparison the two seven-second layouts differ, so the result cannot isolate the contribution of a single detail. Ask independent viewers which brand, offer and action they recall. Claim conversion changes only with measured results from comparable groups.
