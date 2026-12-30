# ZACK_STYLE.md
## Directing a vertical 3D explainer

**Start with an action that needs explaining. Move the camera to the evidence. Finish on a consequence the viewer can see.** In these four shorts, a close-up answers a question raised in the wider view. A change in scale often does the work of a cut.

Use this as a production brief for an original story. The figures below describe these four references. Technical settings and the demo are recommendations for this project.

## Pick the right reference

| Study | Best use | Video frames | REA groups | Story beats | Median motion |
|---|---|---:|---:|---:|---:|
| Time machine | Counterfactuals, failed attempts, callbacks | 1,388 at 30 fps | 13 | 22 | 1.86 |
| Melting ice | Physical effort, elapsed time, irony | 1,241 at 29.97 fps | 9 | 17 | 0.87 |
| Sailing rescue | Geography, moral choices, distance | 1,055 at 29.97 fps | 2 | 13 | 1.50 |
| Narrow car | Mechanical fit, installation, measurements | 816 at 29.97 fps | 5 | 16 | 2.05 |

Motion is median optical flow in pixels per frame at 144 × 256. It includes moving subjects, moving cameras and edits. The car image moves more than twice as far per frame as the ice image by this measure. **Choose the pace to suit the explanation.** A single universal cut interval would lose the patient ice transformation and the continuous geography of the rescue.

## Write to the pictures

1. **Opening, first 0–2 seconds.** Put the verb on screen immediately. A tool bites into a roof, shoulders push against ice, or a sailor turns toward another hull. Write a short declarative sentence. Skip logos, greetings, title cards and introductory questions.
2. **Establish the constraint.** Give the audience a scale reference or a competing goal. The engine has to pass through a narrower opening. The sailor can see both a possible win and a boat in trouble.
3. **Turn the explanation into a chain of physical changes.** For each clause, name the object, what changes, and how the viewer can tell. For an abstract claim, supply a concrete comparison. The ice story briefly switches to bricks, work and payment.
4. **Change direction once the obvious answer seems settled.** Let a spoken contrast coincide with a visual change. A new obstacle, missing object or different viewpoint is usually enough.
5. **End on evidence or reaction.** Use a measurement, a changed ranking, a puzzling expression or an empty space. Allow a beat to read it. None of these four closes with a spoken subscription request.

Write in third person for an account of events. The time-machine example uses second person to put the viewer inside a hypothetical. In the originals the narrator carries the argument while the figures act it out. Start with about 20–23 words for an eight-second test, record a scratch read, then retime the shots to the actual delivery. Check factual claims before recording.

### Before animation, make one row per beat

| Start frame | Spoken idea | Visible cause | Visible result | Camera target | Contact or sound cue |
|---|---|---|---|---|---|
| 0 | What is happening? | An action already underway | The problem appears | Hands and object | First contact |
| … | Why did it happen? | The hidden constraint | A failed attempt | Gap, tool or surface | Stop or scrape |
| … | What changed? | A new action | Proof in the same view | Object and scale reference | Release or impact |

If two neighboring rows show the same thing, combine them or change the evidence. If the viewer needs to read a number, let the camera settle first.

## Direct the camera

**Block the action in 3D before choosing the lens.** Place the subject, the constraint and the result in the same space. Save a camera pose for each. Animate position and a separate look target. Review the path from above so it never travels through a solid object.

| Move | Where to inspect | What to carry into a new shot |
|---|---|---|
| Dive and pull back | Car, frames 0–35 | Enter close enough to see contact, then retreat along a clear axis to show the whole alteration. Keep the paint color visible through the move. |
| Reveal along an eyeline | Time, 150–232 | Begin in front of a face, pass the shoulder and settle on what the character sees. The person may exit once their gaze has handed off attention. |
| Foreground wipe | Ice, 120–149 | Bring a passerby close to the lens. Preserve the hero's direction and reacquire the bright shirt as the obstruction leaves. |
| Follow a route | Race, 191–299 | Pull high enough to see the curved wake and both destinations. The trail shows a decision even with sound muted. |
| Prove a mismatch | Car, 231–262 | Keep the two widths in one perspective. Lock short colored brackets to the edges and clear them once the difference reads. |
| Trade scale for detail | Ice, 675–749 | Lower the lens to the road. Let shoes blur behind the last edge as the puddle takes focus. |
| Return to a prior composition | Time, 1267–1339 | Reuse the view of the opening event after the audience has learned its cause. Preserve the original landmarks. |

**Three.js starting values.** Try a vertical field of view of 55–65° for a traveling wide, 35–45° for a portrait or detail. Adjust distance to control perspective. Start with a fast 6–12 frame transfer and 15–30 frames of readable action at 30 fps. Ease the arrival. For a long tracking shot, let new information enter the frame without stopping at every phrase. These are working values, not recovered camera metadata.

### Frame design and materials

- Use 9:16. Preview at 540 × 960 or 720 × 1280. Finish at 1080 × 1920, 30 fps. The sources are 2160 × 3840. Review at phone size.
- Establish depth with a near edge, a clear working plane and a quieter background. The hoop of a steering wheel, a passing leg and the edge of a boat all establish distance. Keep crucial contact points clear of the caption band.
- Choose one stable color cue per person or object. The red vest against blue water survives a wide pullback. The red plaid shirt links the road and gallery. The cyan car stays recognizable through workshop and street lighting.
- Keep the surface response specific. Use a broad rough highlight on fabric, a tighter reflected strip on paint, irregular glints on water and a cloudy body with brighter edges for ice. Give metal, tires, glass and skin distinct roughness. Add bevels where silhouettes need a glint.
- Outdoors, use one directional key with sky fill and visible contact shadows. Indoors, motivate highlights from windows or practical fixtures. The time story contrasts a cool road with a warmer workshop. The car contrasts warm timber with cyan paint. Preserve local color across the transition.
- Use shallow focus for a selected hand, tool or expression. Keep both planes legible for a width comparison or a rescue route. Limit motion blur to the transfer. The viewer must see the final position.
- Start with a perspective camera, physically based materials, sRGB color textures and linear data maps. Use environment reflections and a shadow receiver. Lock exposure through a move. Tune on the final encoded image before adding bloom or heavy grading.

### Character and object motion

Use a consistent rigged figure when the shot relies on hands or facial expression. Place the skeleton's center of mass over the supporting foot. Show the eyes finding a target, the torso leaning, the hand meeting resistance, then a small recovery. Keep fingers on a handle or surface until release. Plant feet in world space during stance. Use inverse kinematics for contact and inspect elbows and wrists from a side view.

For a moving platform, parent the planted feet and hand targets to the same moving deck. Drive hull pitch, foam and wake from one motion path. For mechanical assembly, set each pivot before animating, confirm clearances from above and parent each part to its carrier only while attached. When an object changes size, keep its supporting face on the ground. A changing scale around its center would make it float.

## Narration, captions and sound

The four audio tracks use a clear, close narrator with conversational stress on the key obstacle or outcome. Everyday action sounds sit underneath. Listen for the vehicle passing in Ice around 3–4 seconds, the water through the first part of Race, and the cutting and welding accents in Car. Use an original voice. Time the sound of contact to the first visible impact. Lower any backing track under speech and leave enough room for the last word. No source voice or music is needed.

**Caption treatment from the four-frame comparison**

- Center one short phrase, usually two to four words. Use bold white mixed-case sans serif with a thin dark edge and subtle shadow. The examples keep a whole phrase visible together.
- The sampled text centers around y = 495–501 on a 640-pixel-high frame, roughly 78% from the top. Start at x = 540, y = 1495 on a 1080 × 1920 canvas. Match visible letter height to roughly 55–65 pixels, then check descenders and phone controls. Font identity is unknown.
- Split on the spoken phrase. Keep numbers with their units when practical. Position a speed label or comparison bar beside the object it explains. Keep such graphics independent of subtitle timing.
- Composite captions after focus and motion blur. Check contrast over the brightest road, sky or water frame. Do a mute pass for action clarity, then an audio-only pass for sentence flow.

## Four patterns worth reusing

**Time machine · failed attempts and a paradox.** The opening loss leads to the workshop at 2.57 s. The first obstruction is a bicycle at about 9.5 s. The second is revealed through headphones near 17.5 s. At 20.03 s the photograph shifts the question from how to why. Around 24.47 s the alternate rescue begins. The workshop then empties, and a bubble holds the repeated events. Keep the environment fixed when changing one cause. Frame data

**Ice · effort made measurable.** Show strain in the back and palms before the clock at 10.14 s. As the block shrinks, change the actor's behavior from pushing to kicking. At 22.52 s focus moves to the last fragment. The puddle leads into a labor analogy, then the gallery at 36.07 s changes what the earlier action meant. Let a physical limit trigger the next behavior. Frame data

**Race · a choice made visible.** Around 6.37 s the course bends away from the fleet. The camera passes one survivor to find the other. The rescue, wait and return share continuous geography. Around 28 s a rapid rotation takes the viewer from the water to the standings. The official moves a name strip before the award appears. Treat the board as an action with a before and after. Frame data

**Car · a series of fit tests.** The cutout is visible from the front in the first three seconds. The oversized engine and brackets around 7.7–8.7 s make the smaller motor necessary. Follow the installation into the cabin, then use a corner, bicycle and measuring tape as progressively clearer tests. Finish on proof at about 25.1 s. Frame data

## Eight-second pilot · an original example

**Premise** — A parcel appears too wide for a narrow slot. Rotating it reveals the missing dimension. This exercises contact, camera movement and proof with one set.

**Scratch narration** — “The box was wider than the slot. But when she turned it on its side, it slid straight through.”

| Frames at 30 fps | Stage direction | Acceptance test |
|---|---|---|
| 0–44 | Begin with hands advancing a teal box into a warm wooden mail slot. Stop on a soft knock. | Both corners visibly catch on the rim. |
| 45–89 | Rise to a view normal to the slot. Show aligned width brackets, then clear them. | The gap and the box share a scale. |
| 90–149 | Pull the parcel clear, rotate it 90° about the insertion axis, and reposition the grip. | No corner intersects the rim. Fingers stay on the box. |
| 150–209 | Follow the narrow edge through the opening. Let the far hand release first. | The near edge crosses the rim visibly. |
| 210–239 | Settle on the far side as the parcel lands. Hold for the last word. | The original box, slot and result remain identifiable. |

For a physically valid setup, make the opening 24 cm wide and 36 cm tall, and the leading box face 30 cm wide and 16 cm tall. Give the parcel enough room to rotate before it reaches the opening. Test at frames 44, 89, 120, 149, 180, 209 and 239.

## Reusable production prompt

> Read ZACK_STYLE.md and the relevant rows of output/study/INDEX.md. Create an original eight-second test about [topic]. Use [reference pattern] for its camera logic. Write the causal chain, a timed narration draft and a frame-numbered shot plan. Show how each spoken claim becomes visible. Use Shot Director to plan camera poses and the Three.js skills to build actual 3D geometry, rigged motion and lighting. Use local assets with documented licenses. Preserve scale, prop identity, hand contact and screen direction. Use a deterministic frame timeline and render 240 frames at 30 fps. Use Webapp Testing to inspect the browser and Watch to review the encoded preview. Inspect every frame around collisions, releases and transitions. Save editable source, MP4, contact sheet, asset credits and a timestamped correction list. Fix the worst issue and compare the same frames before and after. Keep the first pass local and avoid paid services.

## Review before extending the pilot

- [ ] The opening action reads before the first sentence ends.
- [ ] Each move reveals a cause, comparison, choice or consequence.
- [ ] The subject stays recognizable during the fastest move. Shadows touch the supporting surface.
- [ ] Frame-step from six frames before to six after every contact. Check fingers, feet, collisions, continuity and sound timing.
- [ ] Check caption width, placement, spelling and timing against the recorded voice.
- [ ] Inspect the MP4 for dropped frames, blank frames, exposure jumps and a clipped ending. Save the corrected test separately.
- [ ] Expand only after the premise and payoff read clearly with the sound off.

## Evidence and limits

All four user-supplied AV1 files were decoded to 360 × 640 H.264 analysis copies with audio copied through. All 4,500 presentation timestamps matched the originals at FFprobe's reported precision. The complete numbered contact sheets were reviewed at thumbnail size, with 302 Watch previews, larger selected frames and listening passes across all four tracks. Watch sampled at 2 fps. A separate OpenCV pass measured every frame. REA Video returned 29 candidate groups, reviewed visually and annotated. The 68 beats are editorial subdivisions, including reframings within continuous moves. The exact edit points of dissolves are interpretive.

In each annotated CSV, frame0 is zero-based. Seconds are rounded to four decimals. Luma and saturation are frame averages on 0–255 scales. Change is mean absolute grayscale difference from the previous frame. Hist_distance compares color distributions. Flow_px, dx and dy describe image motion on the small analysis grid. Audio_dBFS is mono RMS over the frame interval, not perceived loudness. The first frame has no preceding motion sample. The beat notes describe the enclosing action.

The compressed frames support visual comparisons. They cannot identify the original production software, lens, underlying meshes, voice source or exact lighting rig. Automated face-model download was unavailable. No conclusions depend on face recognition or automated speech transcription.
