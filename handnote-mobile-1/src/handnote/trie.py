class TrieNode:
    __slots__ = ("children", "is_word")
    
    def __init__(self):
        self.children = {}
        self.is_word = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str):
        node = self.root
        for ch in word.lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_word = True

    def suggest(self, prefix: str, k: int = 8):
        prefix = prefix.lower()
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        results = []
        path = list(prefix)

        def dfs(n: TrieNode):
            nonlocal results
            if len(results) >= k:
                return
            if n.is_word:
                results.append(''.join(path))
            for ch, child in n.children.items():
                path.append(ch)
                dfs(child)
                path.pop()
        dfs(node)
        return results