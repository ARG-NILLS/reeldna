# SPEC — ReelDNA trailer, storyline A "It made itself"

GOAL:    the viewer understands that ReelDNA turns a reel into a style contract that rebuilds video, and remembers the mark and `bash install.sh`.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps.
TIME:    22.5 s x 30 = 675 frames. No music bed (no music source available); SFX only, from the bundled offline set.
LOOK:    grounds alternate by world: void #0B0D12, paper #F2F4F8, graphite #131722, signal #4F7BFF.
         ink paper on dark, void on light; accent helix #14E39A on one focus per shot; ultra #8B6CFF only as the second strand.
         display Bricolage Grotesque Bold, hero words 300-330 px (28-31% of height), tracking -3%;
         body Instrument Sans 56-64 px; mono Geist Mono 36-44 px.
         medium: flat vector print, no glow, no gradients except the mark's strand gradient, no grain, no vignette.
OBJECTS: the strand (two sine curves helix/ultra with rungs), the reel frame (9:16 card, graphite, rounded 12 px),
         the contact sheet (8 x 2 frames with Bauhaus shapes and timestamps), the code card (void, mono JSON),
         the gate stamp (amber "exit 2", helix "exit 0"), the mark (open ring + play of three DNA ladders).
MOTION:  enter expo.out 0.35-0.6 s; move/camera power2.inOut / power3.inOut 0.4-0.8 s; exit/zoom-through power3.in 0.25-0.4 s;
         stagger letters 1 frame, words 0.08 s, frames 0.05 s; slams scale 1.5 -> 1 with 12 -> 0 px blur in 0.3 s.
SHOTS:
  s1 0.0-1.6   dot on void splits into two strands that draw outward; rungs fill in; whip left (blur 20 px). [whoosh at whip]
  s2 1.6-3.6   REVERSE whips in from right, underline draws, "engineer any reel" per word; paper floods up from the underline.
  s3 3.6-6.2   paper: 16 reel frames fly into a contact sheet; a helix scan bar sweeps it; frames collapse to centre; graphite iris. [whoosh in, pop on landing]
  s4 6.2-8.8   graphite: "style_spec.json" title; the JSON types itself in a void code card. [typing]
  s5 8.8-11.4  signal floods behind the card; the card tilts into 3D; ENCODED. lands behind it; zoom through the card into void. [whoosh]
  s6 11.4-14.0 void terminal: real hook output; amber "exit 2" stamp, then render line and helix "exit 0"; paper wipes up. [pop, pop]
  s7 14.0-16.6 paper: ANY STYLE. in outline fills solid; ONE SKILL. arrives; a helix line splits the frame onto void. [whoosh]
  s8 16.6-22.5 void: the ring draws, the three ladders draw and lock (impact on lock at 18.25), wordmark wipes in, `$ bash install.sh` types; hold 3 s. [riser cresting at 18.25, impact]
BANNED:  glow, particles, mesh gradients, glass cards, pill chips, corner labels, HUD decoration, everything fading up,
         titles drifting after landing, the logo docked in a corner, three cards in a row, slow creeping push.
QA:      0.0 (dot visible, not black), 1.4 (full helix), 2.6 (REVERSE + underline), 5.0 (contact sheet + scan), 7.9 (JSON fully typed),
         10.2 (tilted card on signal + ENCODED.), 12.3 (exit 2), 13.6 (exit 0), 15.5 (ANY STYLE. solid + ONE SKILL.),
         18.3 (mark locked), 21.0 (full end card).
