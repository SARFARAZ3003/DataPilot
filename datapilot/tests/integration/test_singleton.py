from foundation.semantic_layer.context import SemanticContext, get_semantic_context
c1 = get_semantic_context()
c1.profile = "TEST"
c2 = get_semantic_context()
print(c2.profile)
