# RFC-035: BB Decoder Consolidation

## Status

Approved by explicit user direction on 2026-07-16.

## Confirmed Facts

- `cascade_bb_decoder.py` contains the earlier generic Tanner-graph message-passing model.
- `cascade_bb_spacetime_decoder.py` contains the bottleneck joint-spacetime torus-convolution model selected for the BB reference path.
- Keeping both gives the older model the canonical name and makes the selected model look auxiliary.

## Project Decisions

- Remove the generic Tanner-graph decoder implementation and its dedicated smoke tests.
- Rename `cascade_bb_spacetime_decoder.py` to `cascade_bb_decoder.py`.
- Rename `CascadeBBSpacetimeDecoder` and its config to `CascadeBBDecoder` and `CascadeBBDecoderConfig`.
- Remove the `tanner-graph` training model choice. Keep diagnostic raw-detector MLP and the selected factorized-convolution input mode for now.
- Do not retain import or checkpoint aliases for the removed class names.

## Validation

- Search active source and scripts for removed filenames and class names.
- Compile the package and run BB decoder, factorized-convolution, embedding/readout, and training smoke tests.

## Hypotheses

- None. This RFC changes naming and removes an unselected implementation; it does not make a performance claim.

## Future Work

- Consider removing the remaining model-input selector when the diagnostic raw-detector MLP is no longer needed.
