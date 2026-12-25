# ViMax test (story -> storyboard planner), 2026-12-25

Open-source (MIT) planner: https://github.com/HKUDS/ViMax. Tested in a cloud sandbox only, never on the website or server.
Plan only: script, characters, scenes, shot list. No pictures or video were made (rendering needs a separate `render --confirm`).

## Setup (cloud session)
    git clone --depth 1 https://github.com/HKUDS/ViMax.git src && (cd src && uv tool install .)
    mkdir -p ws/configs && cp agent.local.yaml ws/configs/   # model settings, no key in it
    cd ws && export VIMAX_LLM_API_KEY=proxy-injected VIMAX_IMAGE_API_KEY=proxy-injected VIMAX_VIDEO_API_KEY=proxy-injected
    vimax cli plan idea2video --name NAME --text "STORY" --requirements "60-second kids mini drama, vertical 9:16" --style "bright 3D animated family film" --confirm
    vimax cli status --job JOB_ID        # files land in ws/.working_dir/<session>/idea2video/

The OpenRouter key is saved as a network secret for openrouter.ai on the clipnow.vip environment (Joseph's account, $10 credit added 2026-12-25).
The proxy adds it, so the env vars above are placeholders. Free ":free" models were all overloaded that night, so a paid model is used.

## Result of the first test
- Emma & Bailey snow story: 3 scenes, 14 shots, character sheet, dialogue. Cost $0.056 (openai/gpt-6.1-terra).
- Preview: appplanetusa.com/concepts/vimax-test/ (noindex).
- Notes: asked for 4-6 shots, made 14; one continuity slip (Emma holds cocoa in the bedroom in shot 1); it invents
  character looks, so our real Emma/Bailey references must be fed in before any picture is made.
- Pictures and clips would still be made in Spark Studios (rule 10), using this plan as the shot list.

## First full mini drama (2026-12-25): "The Snowman's Scarf", 70 s, 14 shots
- Plan: ViMax (above). Everything else in Spark Studios (rule 10), using the saved characters "Emma" and "Bailey"
  (ViMax invents looks: always rewrite its picture prompts around the saved characters).
- Pictures: GPT Image 2 with characters, 6 credits each at cost (3 remade for scarf continuity).
- Moving shots: Kling 3, 5 s, photo_url = the approved picture, 42 credits each.
- Talking shots: Seedance 2.5 Flash, 5 s, line in quotes, 151 credits each. Ask for the line "right at the start" and
  "lips move only while she speaks": the first shot-8 try had the mouth moving before the words.
- QA: qa.py's lip-sync check locks onto the wrong face when Bailey or a snowman is in frame. Crop the clip to the
  speaker's face (ffmpeg crop) and re-run `--talking --script`; that is the real measurement. Kling files carry a
  vendor label: re-encode with -map_metadata -1 (assemble.py does this for the final too).
- Assembly: `python3 -I assemble.py CLIPDIR OUT.mp4 --title "..." --music music.mp3 --sfx file@SHOT@SECONDS`
  (talking clips normalized to -18, music ducked under speech, final -16 LUFS).
- Total spent: 1,518 studio credits ($15.18), quote ceiling was 2,400. Preview: appplanetusa.com/concepts/vimax-test/

## Fixes after Joseph's review (v3)
- Shot order: wake up -> window line -> dog wakes (the dog-then-girl-at-window cut felt like a jump).
- Running shot: Kling kept running Emma toward the camera first; used only the last 2.5 s (Kling 3 Pro, 56 credits).
- Sound: talking clips from the video tool carry stray room sound / chimes around the words, which loudness
  normalizing boosted right at the cut. assemble.py now keeps only the spoken words (faster-whisper word times,
  soft edges) and ducks the music with 0.6 s ramps. Total spent 1,574 credits.

## Posted (Joseph 2026-12-25: "Add that video to YouTube")
- v3 added with tools/shorts-factory/post.py: portal post f72e2412ef (media b103a7c984), doglovers YouTube, made for
  kids, playlist PLIspYGX6NRWU (Trailer & Episodes), 2026-12-25 08:00 ET, status approved (the poster cron sends it).
- Backup before the change: /home1/thrypjmy/backups/creators-20261225-052241-before-snowman.json

## v4 (2026-12-25, Joseph: "Remake shot 7")
- The new story check found Bailey morphing at the sneeze in shot 7 (3.4 s). Two Kling 3 Pro remakes (112 credits) morphed
  him at the sneeze too: Kling turns the sneeze into a different, smoother dog. Fix: shot 7 = first 3.1 s of the original.
- Story check across all 14 shots also flagged shot 9 (Bailey smears into the snowman around 2.2-2.8 s) and shot 12 (mug
  handle vanishes for a frame); left for Joseph to decide. Lesson: avoid sneezes/sudden actions for the dog in Kling.
- The 08:00 post had already been uploaded to YouTube as a private scheduled video (g-8fmWUBYgg). It was removed with the
  poster's up_cancel and the post re-queued; the poster uploaded v4 (YouTube id tfI06VLItuk), still 08:00 ET, same playlist.
  To swap a scheduled direct-YouTube post: replace portal-data/creators/<media>.mp4, then up_cancel + status approved.
- Total spent on this drama: 1,742 credits.
