# Evidence Panels

Choose visuals by the question they answer. Put the result next to the example, the annotated image next to the controls, and the workflow map next to the choice it explains. Use the project's existing palette, typography, and motifs. Keep commands and full explanations in Markdown so readers can copy, search, and use them without loading images.

| Reader Question | Visual | Placement |
| --- | --- | --- |
| What does the command change? | Before/after from a real inspection | Beside the command |
| Where are the controls I need? | Annotated screenshot of a real state | Beside the controls table |
| Which path should I use? | A small map of verified entry points and outcomes | Above the workflow examples |
| Who helped design this README? | Owner-requested attribution signature | Near License |

## Before and After

1. Copy a licensed fixture or generate a synthetic one in a temporary directory. Point the app at a temporary config or state directory as needed.
2. Capture the starting state using a read-only tool. Run the real command on the copy, capture the same fields again, and check that the expected difference occurred.
3. Generate the panel from the two results or check its hand-written labels against them. Keep the command, inputs, and comparison source beside the panel. Remove private paths and retain only the relevant output.
4. Embed the panel next to the example. In alt text or the surrounding Markdown, name which property changed and the observed result.

Cov example, run from the checkout after building `target/release/cov`. The probes use the same copied FLAC. Compare its picture attachment, including the label and dimensions.

```sh
scratch=$(mktemp -d)
cp tests/fixtures/fixture.flac "$scratch/01.flac"
touch "$scratch/cov.toml"
ffprobe -v error -show_streams -of json "$scratch/01.flac" > "$scratch/before.json"
target/release/cov --config "$scratch/cov.toml" embed tests/fixtures/artwork.jpg "$scratch/01.flac"
ffprobe -v error -show_streams -of json "$scratch/01.flac" > "$scratch/after.json"
```

Under `streams`, count entries with `disposition.attached_pic == 1`. Cov's fixture starts with zero and finishes with one labelled `Cover (front)` in `tags.comment`. The fixture proof in `assets/readme/build-embedding-proof.py` validates that change before generating its SVG. Report the observed field and fixture scope.

## Annotated Screenshots

1. Capture a state where the product is doing the thing you describe. Use a deterministic fixture, viewport size, and capture source such as a VHS tape.
2. Place two or three short callouts around the real capture. Point to visible controls or output. Keep the underlying pixels intact so labels cannot be mistaken for application UI.
3. Save the overlay source and publish a composed PNG or WebP. Check its attachment points whenever the viewport, UI, or fixture changes. Link to a full-size copy and repeat essential controls and shortcuts in Markdown.

For example, put a `1740 × 624` frame at the bottom of a `1740 × 774` canvas. The annotation SVG uses the same canvas and a transparent area over the original screenshot.

```sh
rsvg-convert picker-annotations.svg -o picker-annotations.png
magick picker-filtered.png -background '#101319' -gravity south -extent 1740x774 \
  picker-annotations.png -compose over -composite \
  -define webp:lossless=true picker-annotated.webp
```

Wire the capture and composition into the repository's media rebuild. Avoid linked raster layers in a published SVG. A single composite renders with the correct positions on GitHub and in image viewers.

## Workflow Choices

Start with the exact entry points, the decision or action on each route, and what each route can write. Read the command implementation and help, then exercise the paths you can run safely. Mark the diagram as an explanation and report any live paths that were unverified.

Use two or three lanes or a short branching diagram. Put the meaningful boundary in the visual. For Cov, `cov open` waits for a browser selection, then saves a sidecar and can embed it. `covit-rs FOLDER` scans for missing covers and fetches provider matches. Its `--dry-run` stops after the local scan. Keep those distinctions in Markdown as well.

Use a readable, static base with arrows and labels. Optional motion may highlight the direction of travel. Keep every decision and path visible with `prefers-reduced-motion` enabled. See [Animated SVG Design](motion/animated-svg-design.md) for SVG checks.

## Attribution Signature

When the owner explicitly asks for attribution, draw a compact SVG around `420 × 70` and display it at roughly 300 px wide. Use the project's palette and one small motif from the hero or interface. Name the credited tool, give the image informative alt text, and link it to the official project. Place it near License.

```html
<p align="center">
  <a href="https://github.com/oil-oil/beautify-github-readme"><img src="assets/readme/made-with-beautify.svg" width="315" alt="README made with beautify-github-readme"></a>
</p>
```

A link added to a README and a submission to an upstream showcase require separate authorization. Use the [upstream showcase instructions](https://github.com/oil-oil/beautify-github-readme/blob/main/SHOWCASE.md) only when asked to submit.

## Verify the Set

- Rebuild the evidence from fixtures. Check that independent probes or assertions reproduce the reported change.
- Render the SVGs and composite images at roughly 900 px and 375 px. Inspect the annotations, label clipping, image contrast, and the reduced-motion fallback where applicable.
- Run the README and media validators from [Validate and Look](../SKILL.md#7-validate-and-look). Preview the GitHub-rendered Markdown, open the expanded images, and check new links.
- Keep the source SVGs, generator, and capture recipe with the media. Leave temporary probes and copied fixtures outside the repository.

Patterns adapted from [Beautify GitHub README's visual direction](https://github.com/oil-oil/beautify-github-readme/blob/main/skills/beautify-github-readme/references/visual-direction.md) and [SVG production guide](https://github.com/oil-oil/beautify-github-readme/blob/main/skills/beautify-github-readme/references/svg-production.md).
