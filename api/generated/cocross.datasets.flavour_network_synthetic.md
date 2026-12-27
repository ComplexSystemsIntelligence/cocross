> Recipes, ingredients and flavour compounds: a teaching example. A small chain recipe - ingredient - compound in the spirit of the flavour network of Ahn et al. (2011, doi:10.1038/srep00196).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html

# cocross.datasets.flavour_network_synthetic

cocross.datasets.flavour_network_synthetic(*n_recipes=48*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#flavour_network_synthetic)

Recipes, ingredients and flavour compounds: a teaching example.

A small chain *recipe - ingredient - compound* in the spirit of the flavour network of Ahn et al. (2011, doi:10.1038/srep00196). The recipes are synthetic: each is drawn mostly from the ingredient pool of one of four cuisines, with an occasional borrowed ingredient. The ingredient-compound links are a simplified, illustrative selection of well-known key aroma compounds, not measured data.

Parameters:

**n_recipes**int, default 48

**random_state**int, optional, default 0

Returns:

**schema**Schema

Relations `recipe-ingredient` (binary) and `ingredient-compound` (binary).

**truth**dict

`labels` (cuisine of recipes and ingredients), `orders`, `cells`, `cuisines`, `params`.

Examples

```
>>> s, truth = flavour_network_synthetic(random_state=0)
>>> [r.name for r in s.relations]
['recipe-ingredient', 'ingredient-compound']

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
