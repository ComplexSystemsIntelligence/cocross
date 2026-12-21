> Weight transforms, signed helpers and resampling of uncertain weights. Heavy-tailed weights let one or two links decide an order, so a relation can be rescaled before the fit: log1p, ranks, thresholding to a binary pattern, row…

Source: https://complexsystemsintelligence.github.io/cocross/api/weights.html

# Weights, signs and uncertainty

Weight transforms, signed helpers and resampling of uncertain weights.

Heavy-tailed weights let one or two links decide an order, so a relation can be rescaled before the fit: `log1p`, ranks, thresholding to a binary pattern, row or column normalisation, or the chi-square scaling of correspondence analysis (iterating the weighted barycentre without rank normalisation is reciprocal averaging, Hill 1973, doi:10.2307/2258931). Transforms keep the sign of every entry so signed relations stay signed.

Uncertain weights are handled by resampling: [`sample_weights()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights) returns perturbed copies of a schema (bootstrap of links, multiplicative lognormal noise, intervals, triangular fuzzy numbers through random alpha-cuts); fitting each copy gives an ensemble of orders, rank intervals and a stability index.

Transforms of the link weights, signed helpers and resampled weights.

## Functions

| [`transform_matrix`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix)(matrix[, how, threshold]) | Rescale the weights of one matrix, keeping signs. |
|---|---|
| [`apply_transform`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html#cocross.weights.apply_transform)(schema[, how, relations, ...]) | A copy of a schema with transformed relation weights. |
| [`apply_element_weights`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_element_weights.html#cocross.weights.apply_element_weights)(schema[, sets, power, ...]) | A copy of a schema whose link weights carry the element weights. |
| [`split_signed`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html#cocross.weights.split_signed)(matrix) | Split a signed matrix into its attractive and repulsive parts. |
| [`to_signed`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html#cocross.weights.to_signed)(matrix[, center, scale]) | Turn a non-negative matrix into a signed one by centring. |
| [`negative_share`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html#cocross.weights.negative_share)(matrix) | Share of the absolute weight carried by negative links. |
| [`alpha_cut`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.alpha_cut.html#cocross.weights.alpha_cut)(low, mode, high, alpha) | Alpha-cut of triangular fuzzy numbers `(low,mode,high)`. |
| [`sample_weights`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights)(schema[, n, scale, how, rng, ...]) | Perturbed copies of a schema for uncertainty analysis. |

## Constants

`TRANSFORMS`

One of `'none'`, `'log1p'`, `'sqrt'`, `'rank'`, `'binary'`, `'row'`, `'col'`, `'chi2'`, `'residual'`.
