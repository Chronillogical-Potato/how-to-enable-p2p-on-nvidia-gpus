# Pictures

The pictures the pages show, each with the file that makes it. Change the source, then render it again.

- [`which-setup/`](which-setup): which setup for your cards, for inference and for training (the README's picture).
  `gen.py` writes `which-setup.html` (layout in `style.css`); `node render.mjs` renders it to PNG. The same files are in
  VRAMShare's repository: change them in both.
- Infographics of each setup (`infographic*.png`) and the repository's social preview, made by `make_infographic.py`.
