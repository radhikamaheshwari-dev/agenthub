
class ChunkingService:
    def __init__(self, size, overlap):
        if size <= 0:
            raise ValueError("Chunk size must be greater than zero.")

        if overlap < 0 or overlap >= size:
            raise ValueError("Overlap must be between zero and chunk size.")

        self.size = size
        self.overlap = overlap

    def split(self, text):
        if not text or not text.strip():
            return []

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        chunks = []
        current_words = []

        for paragraph in paragraphs:
            words = paragraph.split()

            while words:
                remaining = self.size - len(current_words)

                if len(words) <= remaining:
                    current_words.extend(words)
                    words = []
                else:
                    current_words.extend(words[:remaining])
                    words = words[remaining:]

                    chunks.append(" ".join(current_words))

                    if self.overlap:
                        current_words = current_words[-self.overlap:]
                    else:
                        current_words = []

        if current_words:
            chunks.append(" ".join(current_words))

        return chunks
