class AutoTokenizer:
    def __init__(self, vocab=None):
        self.vocab = vocab or {}

    @classmethod
    def from_pretrained(cls, model_path):
        # Return a dummy tokenizer that splits on spaces and joins
        return cls()

    def encode(self, text, return_tensors=None):
        # Simple tokenization: split words, map to indices
        tokens = [len(word) for word in text.split()]
        if return_tensors == "pt":
            # Return a nested list to simulate tensor
            return [tokens]
        return tokens

    def decode(self, token_ids, skip_special_tokens=False):
        # Reverse of encode: just join numbers as chars
        return " ".join(str(t) for t in token_ids)
