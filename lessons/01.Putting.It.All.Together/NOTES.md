# Lesson 01: Putting It All Together

The closing review of the course: first the order to work in, then the toolbox of ingredients, then one complex piece of animation that uses many of them.

| | |
|---|---|
| Number | 01 of 16, in the order we study them |
| Length | 21 minutes 24 seconds |
| Studied | 1 December 2026. Full speech transcript read, frames sampled across the whole video, demonstrations measured |

## Walkthrough
The whole lesson in order, in our own words. The word for word transcript is not published.

| ID | From | To | What is taught |
|---|---|---|---|
| SK01.01 | 0:00 | 1:58 | You do not need every skill to work as an animator, but handling any kind of scene does take the whole set, and understanding it is the easiest route. The job starts with a storyboard (it may be very rough) and probably some design. The board is then filmed in time with the sound, called a Leica reel or animatic, to check that the story reads. |
| SK01.02 | 1:56 | 2:25 | The animator takes over and plans on paper, usually in small thumbnails. |
| SK01.03 | 2:25 | 3:38 | **Keys** come next. They are the big drawings that must be there to tell the story, closely tied to the thumbnails, and the only ones with circled numbers. |
| SK01.04 | 3:38 | 4:06 | **Extremes** are any other drawings that have to be there to get the character across, usually the contacts of the feet. |
| SK01.05 | 4:06 | 5:55 | **Passing positions** go in between, such as the middle of a step. That completes a solid structure. Each stage is filmed and tested (animatic, keys, extremes, passing positions), so the scene reads clearly to anyone before it is developed further. |
| SK01.06 | 5:55 | 7:19 | **Several straight ahead runs** follow: the most important thing first, then the second, third and fourth, then loose parts such as cloth, hair, tails and soft flesh. |
| SK01.07 | 7:19 | 10:20 | Careful planning gives structure and the straight ahead runs give flow. If that sounds cold: Bill Tytla, remembered for very emotional animation (Stromboli, the giant of Night on Bald Mountain, scenes in Dumbo), is described by colleagues as an intense man who was also a most patient planner, working through tiny drawings before the large ones. With the method settled, the lesson turns to its ingredients. |
| SK01.08 | 10:20 | 11:31 | Good keys give **clarity**. **Weight** is shown through change and anticipation. |
| SK01.09 | 11:31 | 12:06 | **Flexibility, first tool: overlapping action.** Move things in parts, one following another, so the action unfolds. |
| SK01.10 | 12:06 | 12:27 | **Flexibility, second tool: successive breaking of joints.** Letting the joints bend one after another gives as much looseness as is needed. |
| SK01.11 | 12:27 | 13:05 | **Accents** with body, head, hands or feet give vitality. The board adds: get there early. Anticipating an action or an accent makes it stronger. |
| SK01.12 | 13:05 | 13:25 | **Stagger exposures**, or vibrations, are one more tool. |
| SK01.13 | 13:25 | 14:04 | **Compression and distension**, better known as squash and stretch (the speaker prefers his wording, to avoid the idea of mushy drawings). Broad or subtle, it adds life and more change. |
| SK01.14 | 14:04 | 15:15 | **Different walks and runs** stress the differences between people and between things. No two people walk alike. A walk is built from tempo, contacts, passing positions, downs and ups, squash and stretch and broken joints, and the same applies to animals. |
| SK01.15 | 15:15 | 15:45 | In **dialogue**, the performance should progress somewhere. |
| SK01.16 | 15:45 | 18:00 | All of this can be used broadly or very subtly. A complex piece is shown slowed down with its devices labelled, then replayed (table below). |
| SK01.17 | 18:00 | 19:12 | This is what long experience, the speaker's and earlier animators', has found reliable. Test it yourself and do not accept it on authority alone. It settles in gradually with use. |
| SK01.18 | 19:12 | 21:24 | There is no hidden advanced course, only more detail and examples; the rest is talent. Asked for a class on putting it together, the answer is that this is the student's job: take these ingredients, cook them your own way and drop what you dislike. Applause and credits (copyright 2008). |

## The complex piece, in order
The labels summarise what the screen and the narration name, from 16:16.

| From | Device |
|---|---|
| 16:21 | A hand accent |
| 16:27 | A large wind up anticipation with breaking joints |
| 16:41 | The head delayed |
| 16:44 | A further anticipation with a vibration, then elongated inbetweens |
| 16:53 | A run on fours |
| 17:00 | A squash down, then an old style glide on twos |
| 17:10 | A head turning right round, which no real head could do |
| 17:15 | Back to ones, head delayed |
| 17:23 | Skips |
| 17:28 | Hair and flapping parts, added later |
| 17:34 | A jump, a big compression, then a leap out of the picture taking at least five drawings to leave |
| 17:46 | The whole piece replayed |

## Timing seen in the demonstrations
Measured by comparing frames. The copy studied runs at 29.97 frames a second; the figures are converted to film frames at 24 a second, so allow a frame either way.

| At | Movement | What was measured |
|---|---|---|
| 10:42 | Key drawings of a rabbit | 13 pictures, each held between about half a second and two and a half seconds |
| 13:15 | Shivering figure | A new picture on almost every frame, drawn from a small set (about 17 distinct pictures in some 60 changes) in a back and forth order |
| 14:53 | Fox walk | The picture repeats every 24 frames |
| 15:01 | Plain figure walk | The picture repeats every 24 frames |
| 14:56 | Walk of a figure with a block head | The picture repeats every 32 frames |
| 15:04 | Horse walk | The picture repeats every 32 frames |
| 13:53 | Running cat | The picture repeats every 36 frames |
| 17:46 to 18:00 | Replay of the complex piece | Mostly ones. Twos in the first second and again from about 17:54 to 17:55, where the glide comes |
| about 17:52 | The run in the replay | A new drawing on every frame, with a contact pose returning about every 4 frames. Our reading is that "on fours" here means four frames a step |

## Practice
Our own code and our own character. Each file draws one test picture and checks itself. Run from `code/` with Python 3 and Pillow:

```
python 01.method.in.passes.py
```

| File | Practises | Points | The file checks |
|---|---|---|---|
| [01.method.in.passes.py](code/01.method.in.passes.py) | Keys, extremes, passing positions, straight ahead runs | SK01.03 to 06 | The hop only travels forward and starts and ends on the ground |
| [02.flexibility.py](code/02.flexibility.py) | Breaking joints, overlapping action | SK01.09, 10 | Every joint arrives; eyes, head and hair start one after another |
| [03.accent.stagger.squash.py](code/03.accent.stagger.squash.py) | Weight, early accents, stagger, squash and stretch | SK01.08, 11 to 13 | The ball keeps its area; the hit and the stagger land where set |
| [04.walks.runs.dialogue.py](code/04.walks.runs.dialogue.py) | Two walks, a run, dialogue that progresses | SK01.14, 15 | Walks keep a foot down; the run leaves the ground |

The frame counts inside the practice files (such as an accent 3 frames early, or the stagger order) are our own choices for the exercise.

![One hop built in passes](drawings/01.method.in.passes.jpg)

![Breaking joints and overlapping action](drawings/02.flexibility.jpg)

![Weight, accents, stagger, squash and stretch](drawings/03.accent.stagger.squash.jpg)

![Walks, a run and dialogue](drawings/04.walks.runs.dialogue.jpg)

## Limits
* The speech was transcribed by machine. Names and terms were corrected using the whiteboard and general knowledge, and the audio was not checked by ear.
* The picture is small (540 by 360) and carries French subtitles.
* Frames were sampled and measured by program. Not every frame was looked at one by one.
* The playback rate of the slowed section is not known, so no counts are taken from it.
* The practice pictures are still sheets. They have not been played as moving tests.
