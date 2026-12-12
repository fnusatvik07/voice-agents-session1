# The Session 1 slide deck (source)

`slides.py` writes every slide (`project/slides/*.html`) from one script; `project/deck.css` is the look.
Pictures and videos are referenced by the ids they were uploaded under (`blobs2.json`).
`python3 slides.py preview` builds local preview pages; `python3 slides.py publish` writes the slide files.
(Paths at the top of `slides.py` point to the folder it was first built in; adjust them if you rebuild.)
