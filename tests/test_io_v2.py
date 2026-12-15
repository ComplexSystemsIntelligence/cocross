"""Tests of the v2 additions to cocross.io (triples, Turtle, RDF) and cocross.schema
(block matrix, multipartite graph)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp

from cocross import CoCross, Schema
from cocross import datasets as ds
from cocross import io

PRODUCT_TRIPLES = [
    ("ex:bike", "rdf:type", "ex:Product"),
    ("ex:scooter", "a", "ex:Product"),
    ("ex:frame", "rdf:type", "ex:Component"),
    ("ex:motor", "rdf:type", "ex:Component"),
    ("ex:bike", "ex:hasComponent", "ex:frame"),
    ("ex:scooter", "ex:hasComponent", "ex:frame"),
    ("ex:scooter", "ex:hasComponent", "ex:motor"),
    ("ex:bike", "ex:annualVolume", '"1200"^^xsd:integer'),
    ("ex:scooter", "ex:annualVolume", 800),
    ("ex:frame", "ex:unitCost", "85.5"),
    ("ex:frame", "rdfs:label", '"Bike frame"@en'),
    ("ex:frame", "ex:substitutes", "ex:motor"),
]


def _dense(schema: Schema, name: str) -> np.ndarray:
    return schema.relation(name).matrix.toarray()


def _same_tables(a: Schema, b: Schema) -> bool:
    """Same sets (by label) and same relation matrices up to element order."""
    if set(a.sets) != set(b.sets):
        return False
    for ra in a.relations:
        rb = next((r for r in b.relations if (r.source, r.target) == (ra.source, ra.target)), None)
        if rb is None:
            return False
        ia = [b.sets[ra.source].labels.index(x) for x in a.sets[ra.source].labels]
        ja = [b.sets[ra.target].labels.index(x) for x in a.sets[ra.target].labels]
        if not np.allclose(ra.matrix.toarray(), rb.matrix.toarray()[np.ix_(ia, ja)]):
            return False
    return True


# ------------------------------------------------------------- from_triples
def test_from_triples_classes_relations_weights_labels():
    s = io.from_triples(
        PRODUCT_TRIPLES,
        literal_weights={"ex:annualVolume": "Product", "ex:unitCost": "Component"},
        label="rdfs:label",
    )
    assert list(s.sets) == ["Product", "Component"]
    assert s.sets["Product"].labels == ["bike", "scooter"]
    assert s.sets["Component"].labels == ["Bike frame", "motor"]
    np.testing.assert_allclose(s.sets["Product"].weights, [1200.0, 800.0])
    # the motor has no unit cost: it gets the mean of the set
    np.testing.assert_allclose(s.sets["Component"].weights, [85.5, 85.5])
    assert [r.name for r in s.relations] == ["hasComponent", "substitutes"]
    np.testing.assert_array_equal(_dense(s, "hasComponent"), [[1, 0], [1, 1]])
    sub = s.relation("substitutes")
    assert sub.one_mode and sub.source == "Component"
    np.testing.assert_array_equal(sub.matrix.toarray(), [[0, 1], [0, 0]])
    rdf = s.meta["rdf"]
    assert rdf["iris"]["Component"] == ["ex:frame", "ex:motor"]
    assert rdf["classes"] == {"Product": "ex:Product", "Component": "ex:Component"}
    assert rdf["predicates"]["hasComponent"] == "ex:hasComponent"
    assert sub.meta["predicate"] == "ex:substitutes"
    assert rdf["weights"] == {"Product": "ex:annualVolume", "Component": "ex:unitCost"}


def test_from_triples_symmetric_and_owl_symmetric_property():
    s = io.from_triples(PRODUCT_TRIPLES, symmetric=["ex:substitutes"])
    np.testing.assert_array_equal(_dense(s, "substitutes"), [[0, 1], [1, 0]])
    decl = [*PRODUCT_TRIPLES, ("ex:substitutes", "rdf:type", "owl:SymmetricProperty")]
    s2 = io.from_triples(decl)
    np.testing.assert_array_equal(_dense(s2, "substitutes"), [[0, 1], [1, 0]])
    assert "SymmetricProperty" not in s2.sets


def test_from_triples_untyped_ambiguous_and_min_links():
    triples = [
        ("ex:a1", "a", "ex:A"),
        ("ex:a2", "a", "ex:A"),
        ("ex:b1", "a", "ex:B"),
        ("ex:a1", "ex:knows", "ex:b1"),
        ("ex:a2", "ex:knows", "ex:b1"),
        ("ex:a1", "ex:knows", "ex:a2"),
        ("ex:a1", "ex:likes", "ex:x"),  # x is untyped: class Thing
    ]
    s = io.from_triples(triples)
    assert list(s.sets) == ["A", "B", "Thing"]
    names = sorted(r.name for r in s.relations)
    assert names == ["A.knows.A", "A.knows.B", "likes"]
    s2 = io.from_triples(triples, min_links=2)
    assert [r.name for r in s2.relations] == ["knows"]
    assert ("A", "ex:knows", "A", 1) in s2.meta["rdf"]["dropped"]


def test_from_triples_full_iris_match_prefixed_names_and_vocabulary_is_skipped():
    ns = "http://example.org/kg#"
    triples = [
        (f"<{ns}Product>", "rdf:type", "rdfs:Class"),
        ("ex:Product", "rdfs:subClassOf", "ex:Thing"),
        (f"<{ns}bike>", "<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>", f"<{ns}Product>"),
        ("ex:frame", "a", "ex:Component"),
        (f"{ns}bike", "ex:hasComponent", "ex:frame"),
        ("ex:hasComponent", "rdfs:domain", "ex:Product"),
    ]
    s = io.from_triples(triples, prefixes={"ex": ns})
    assert list(s.sets) == ["Product", "Component"]
    assert s.sets["Product"].labels == ["bike"]
    assert s.meta["rdf"]["iris"]["Product"] == ["ex:bike"]
    assert s.meta["rdf"]["prefixes"]["ex"] == ns
    np.testing.assert_array_equal(_dense(s, "hasComponent"), [[1]])


def test_from_triples_dataframe_and_weights():
    df = pd.DataFrame(
        {
            "s": ["m1", "m1", "m2", "m1", "m1", "m2", "p1", "p2"],
            "p": ["uses", "uses", "uses", "uses", "type", "type", "type", "type"],
            "o": ["p1", "p2", "p2", "p1", "Machine", "Machine", "Part", "Part"],
            "w": [2.0, 1.0, 3.0, 0.5, np.nan, np.nan, np.nan, np.nan],
        }
    )
    s = io.from_triples(df, type_predicate="type")
    assert list(s.sets) == ["Machine", "Part"]
    # repeated weighted links are added up
    np.testing.assert_allclose(_dense(s, "uses"), [[2.5, 1.0], [0.0, 3.0]])
    s3 = io.from_triples(df[["s", "p", "o"]], type_predicate="type")
    np.testing.assert_allclose(_dense(s3, "uses"), [[1.0, 1.0], [0.0, 1.0]])


def test_from_triples_errors():
    with pytest.raises(ValueError):
        io.from_triples([("a", "b")])
    with pytest.raises(ValueError):
        io.from_triples(PRODUCT_TRIPLES, min_links=0)
    with pytest.raises(KeyError):
        io.from_triples(PRODUCT_TRIPLES, literal_weights={"ex:annualVolume": "Nope"})


def test_from_triples_weight_list_gives_weights_to_subject_class():
    s = io.from_triples(PRODUCT_TRIPLES, literal_weights=["ex:annualVolume"])
    np.testing.assert_allclose(s.sets["Product"].weights, [1200.0, 800.0])
    assert s.sets["Component"].weights is None


# --------------------------------------------------------------- to_triples
def test_to_triples_round_trip_binary_and_weighted():
    s, _ = ds.make_star(12, (6, 8), n_blocks=2, weights="counts", random_state=0)
    s.sets["object"].weights = np.arange(1.0, 13.0)
    t = io.to_triples(s)
    assert all(len(x) == 3 for x in t)
    back = io.from_triples(t, literal_weights=["ex:weight"])
    assert list(back.sets) == list(s.sets)
    for r, rb in zip(s.relations, back.relations):
        assert rb.name == r.name
        np.testing.assert_array_equal(rb.matrix.toarray(), (r.matrix.toarray() != 0).astype(float))
    np.testing.assert_allclose(back.sets["object"].weights, np.arange(1.0, 13.0))
    tw = io.to_triples(s, link_weights=True)
    assert all(len(x) == 4 for x in tw if x[1] not in ("rdf:type", "ex:weight", "rdfs:label"))
    back_w = io.from_triples(tw)
    for r, rb in zip(s.relations, back_w.relations):
        np.testing.assert_allclose(rb.matrix.toarray(), r.matrix.toarray())


def test_to_triples_labels_one_mode_and_model_positions():
    s = ds.davis_southern_women()
    t = io.to_triples(s)
    # labels with spaces are written as rdfs:label literals and read back
    assert ("ex:Evelyn_Jefferson", "rdfs:label", '"Evelyn Jefferson"') in t
    back = io.from_triples(t, label="rdfs:label")
    assert back.sets["woman"].labels == s.sets["woman"].labels
    assert _same_tables(s, back)
    d, _ = ds.make_dsm(10, 2, buses=0, random_state=0)
    assert _same_tables(d, io.from_triples(io.to_triples(d)))
    m = CoCross(n_init=2, random_state=0).fit(d)
    tm = io.to_triples(m)
    pos = {x[0]: int(x[2].split('"')[1]) for x in tm if x[1] == "ex:position"}
    assert sorted(pos.values()) == list(range(10))


def test_to_triples_keeps_rdf_identifiers_and_full_namespace():
    s = io.from_triples(PRODUCT_TRIPLES, literal_weights={"ex:annualVolume": "Product"})
    t = io.to_triples(s)
    assert ("ex:bike", "rdf:type", "ex:Product") in t
    assert ("ex:scooter", "ex:hasComponent", "ex:motor") in t
    assert any(x[0] == "ex:bike" and x[1] == "ex:annualVolume" for x in t)
    plain = Schema()
    plain.add_relation("a", "b", np.eye(2))
    tf = io.to_triples(plain, prefix="http://example.org/x#")
    assert tf[0] == ("<http://example.org/x#a_0>", "rdf:type", "<http://example.org/x#a>")


# ------------------------------------------------------------ Turtle reader
TTL = r'''
# a comment with a <fake iri> and "quotes"
@prefix ex: <http://example.org/p#> .
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
@base <http://example.org/base/> .

ex:bike a ex:Product ;
    ex:name "City \"bike\""@en, 'Stadtrad'@de ;
    ex:volume 1200 ; ex:cost 85.5 ; ex:ratio 1.5e2 ; ex:active true ;
    ex:note """two
lines""" ;
    ex:made <frame#1>, ex:frame.v2 ;
    ex:code "A-1"^^xsd:string ;
    .
_:b1 ex:hasComponent ex:bike .
'''


def test_read_turtle_subset():
    triples, prefixes = io.read_turtle(TTL)
    assert prefixes == {"ex": "http://example.org/p#", "xsd": "http://www.w3.org/2001/XMLSchema#"}
    assert triples[0] == ("ex:bike", "rdf:type", "ex:Product")
    objs = [o for s, p, o in triples]
    assert '"City \\"bike\\""@en' in objs
    assert '"Stadtrad"@de' in objs
    assert '"1200"^^xsd:integer' in objs
    assert '"85.5"^^xsd:decimal' in objs
    assert '"1.5e2"^^xsd:double' in objs
    assert '"true"^^xsd:boolean' in objs
    assert '"two\\nlines"' in objs
    assert "<http://example.org/base/frame#1>" in objs
    assert "ex:frame.v2" in objs
    assert '"A-1"^^xsd:string' in objs
    assert ("_:b1", "ex:hasComponent", "ex:bike") in triples
    assert len(triples) == 12


def test_read_turtle_errors():
    with pytest.raises(ValueError, match="not supported"):
        io.read_turtle("@prefix ex: <http://e.org/> . ex:a ex:p [ ex:q ex:b ] .")
    with pytest.raises(ValueError, match="line 2"):
        io.read_turtle("@prefix ex: <http://e.org/> .\nex:a ex:p ex:b ex:c .")
    with pytest.raises(ValueError):
        io.read_turtle("@prefix ex: <http://e.org/> . ex:a ex:p")


def test_write_turtle_round_trip(tmp_path):
    s = io.from_triples(PRODUCT_TRIPLES, literal_weights={"ex:annualVolume": "Product"}, label="rdfs:label")
    t = io.to_triples(s)
    path = tmp_path / "kg.ttl"
    text = io.write_turtle(t, path, prefixes={"ex": "http://example.org/p#"})
    assert path.read_text() == text
    assert "ex:bike a ex:Product" in text
    triples, prefixes = io.read_turtle(path)
    assert sorted(triples) == sorted(tuple(x) for x in t)
    back = io.from_triples(
        triples, prefixes=prefixes, literal_weights=["ex:annualVolume"], label="rdfs:label"
    )
    assert _same_tables(s, back)
    with pytest.raises(ValueError):
        io.write_turtle([("ex:a", "ex:p", "ex:b", 1.0)])
    with pytest.raises(ValueError, match="unknown prefixes"):
        io.write_turtle([("foo:a", "ex:p", "ex:b")])


def test_turtle_round_trip_of_generated_schema():
    s, _ = ds.make_chain((6, 5, 4), n_blocks=2, random_state=0)
    triples, prefixes = io.read_turtle(io.write_turtle(io.to_triples(s)))
    back = io.from_triples(triples, prefixes=prefixes)
    assert list(back.sets) == list(s.sets)
    for name in s.sets:
        assert back.sets[name].labels == s.sets[name].labels
    assert _same_tables(s, back)


# ----------------------------------------------------------------- from_rdf
def test_from_rdf_matches_builtin_reader():
    rdflib = pytest.importorskip("rdflib")
    path = ds.product_knowledge_graph().meta["path"]
    kw = dict(literal_weights={"ex:annualVolume": "Product", "ex:unitCost": "Component"}, label="rdfs:label")
    s1 = io.from_rdf(path, **kw)
    s2 = ds.product_knowledge_graph()
    assert _same_tables(s2, s1)
    for name in s2.sets:
        w1, w2 = s1.sets[name].weights, s2.sets[name].weights
        assert (w1 is None) == (w2 is None)
        if w1 is not None:
            order = [s1.sets[name].labels.index(x) for x in s2.sets[name].labels]
            np.testing.assert_allclose(w1[order], w2)
    g = rdflib.Graph()
    g.parse(path, format="turtle")
    s3 = io.from_rdf(g, **kw)
    assert _same_tables(s1, s3)
    assert list(s1.sets) == list(s3.sets)  # deterministic order


def test_from_rdf_without_rdflib(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake(name, *args, **kwargs):
        if name == "rdflib" or name.startswith("rdflib."):
            raise ImportError("no rdflib")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake)
    with pytest.raises(ImportError, match="pip install rdflib"):
        io.from_rdf("anything.ttl")


# ---------------------------------------------------------- schema additions
def test_block_matrix_star_arrowhead_and_orders():
    s, truth = ds.make_star(10, (4, 6), n_blocks=2, random_state=0)
    B, off = s.block_matrix()
    assert B.shape == (20, 20) and sp.issparse(B)
    assert off == {"object": (0, 10), "attr1": (10, 14), "attr2": (14, 20)}
    assert (B != B.T).nnz == 0
    dense = B.toarray()
    # arrowhead: no block between two leaves, nothing on the diagonal
    assert not dense[10:14, 14:20].any() and not dense[0:10, 0:10].any()
    np.testing.assert_array_equal(dense[0:10, 10:14], s.relations[0].matrix.toarray())
    B2, _ = s.block_matrix(truth["orders"])
    o, a = truth["orders"]["object"], truth["orders"]["attr1"]
    np.testing.assert_array_equal(B2.toarray()[0:10, 10:14], s.relations[0].matrix.toarray()[np.ix_(o, a)])
    m = CoCross(n_init=2, random_state=0).fit(s)
    B3, _ = s.block_matrix(m)
    assert B3.nnz == B.nnz
    Bu, _ = s.block_matrix(symmetric=False)
    assert Bu.nnz == B.nnz // 2 and not Bu.toarray()[10:, :10].any()


def test_block_matrix_chain_cycle_one_mode_and_subset():
    s, _ = ds.make_chain((4, 5, 6), n_blocks=2, random_state=0)
    B, off = s.block_matrix()
    d = B.toarray()
    assert not d[off["A"][0] : off["A"][1], off["C"][0] : off["C"][1]].any()  # block tridiagonal
    cyc, _ = ds.make_cycle((4, 4, 4), n_blocks=2, random_state=0)
    dc = cyc.block_matrix()[0].toarray()
    assert dc[0:4, 8:12].any() and dc[8:12, 0:4].any()  # block cyclic
    mp, _ = ds.make_multipartite([("P", "A"), ("P", "P")], k=2, sizes={"P": 6, "A": 4}, random_state=0)
    dm, offm = mp.block_matrix()
    np.testing.assert_array_equal(dm.toarray()[0:6, 0:6], mp.relation("P-P").matrix.toarray())
    sub, offs = s.block_matrix(sets=["C", "B"])
    assert sub.shape == (11, 11) and offs == {"C": (0, 6), "B": (6, 11)}
    with pytest.raises(KeyError):
        s.block_matrix(sets=["Z"])
    with pytest.raises(TypeError):
        s.block_matrix(orders=[1, 2, 3])


def test_to_multipartite_nodes_edges_and_parallel_relations():
    s = Schema()
    s.add_relation("woman", "event", np.array([[1, 2], [0, 1]]), name="attends")
    s.add_relation("woman", "event", np.array([[1, 0], [0, 0]]), name="hosts")
    s.add_relation("event", "event", np.array([[0, 1], [3, 0]]), name="follows")
    s.add_set("woman", ["Ann", "Bea"], weights=[2.0, 1.0])
    G = s.to_multipartite()
    assert G.graph["sets"] == ["woman", "event"]
    assert G.number_of_nodes() == 4
    assert G.nodes["woman:Ann"] == {"set": "woman", "label": "Ann", "index": 0, "subset": 0, "weight": 2.0}
    e = G.edges["woman:Ann", "event:event[0]"]
    assert e["weight"] == 2.0 and e["relation"] == "attends" and e["relations"] == ["attends", "hosts"]
    assert G.edges["woman:Ann", "event:event[1]"]["weight"] == 2.0
    # asymmetric one-mode relation: both directions added
    assert G.edges["event:event[0]", "event:event[1]"]["weight"] == 4.0
    import networkx as nx

    pos = nx.multipartite_layout(G)
    assert len(pos) == 4


def test_schema_meta_is_copied():
    s = ds.davis_southern_women()
    c = s.copy()
    assert c.meta["source"] == s.meta["source"]
    c.meta["note"] = "x"
    assert "note" not in s.meta
