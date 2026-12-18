"""Kolejka o ograniczonej pojemności. Treść: README.md. Testy: learn task test <id>."""
import threading


class OgraniczonaKolejka:
    def __init__(self, pojemnosc):
        raise NotImplementedError

    def put(self, element, timeout=None):
        raise NotImplementedError

    def get(self, timeout=None):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError
