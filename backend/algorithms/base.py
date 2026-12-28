class Algorithm:
    id = ""
    name = ""
    group = ""

    def run(self, grid, robots, hazard, recorder) -> bool:
        """Trả True nếu cứu được hết nạn nhân, False nếu không."""
        raise NotImplementedError
