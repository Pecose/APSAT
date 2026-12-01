from pathlib import Path
import hashlib
import tarfile

root = Path(__file__).resolve().parent
expected = "d8e830463ec3f5fc2f02449d04334026c2d91d37246f2a4cd715a96d23019d0b"
data = b"".join((root / f"part{i:02d}").read_bytes() for i in range(8))
assert len(data) == 23336 and hashlib.sha256(data).hexdigest() == expected, "Archive corrompue"
archive = root / "apsat_sources_2026-12-01.tar.xz"
archive.write_bytes(data)
dest = root / "sources"
dest.mkdir(exist_ok=True)
with tarfile.open(archive, "r:xz") as tf:
    files = [member for member in tf.getmembers() if member.isfile()]
    assert len(files) == 35
    for member in files:
        name = Path(member.name)
        assert not name.is_absolute() and ".." not in name.parts
        content = tf.extractfile(member).read()
        (dest / name.name).write_bytes(content)
print(f"Archive vérifiée : {len(files)} fichiers extraits dans {dest}")
