import os
import datetime

from xml_konwerter import konwertujdok

NIP = "7575128917"
NIP_NABYWCA = "1159399690"

_DATA_WYSTAWIENIA = "DATA_WYSTAWIENIA"
_NIP = "NIP"
_NIP_NABYWCA = "NIP_NABYWCA"
_NUMER_FAKTURY = "NUMER_FAKTURY"

_FAKTURA_WZORZEC = "FA_3_Przykład_9_pattern.xml"


def _workdir() -> str:
    return os.path.join(os.path.dirname(__file__), 'worktemp')


def _temp_dir() -> str:
    tmp_dir = os.path.join(_workdir(), "tmp")
    if not os.path.exists(tmp_dir):
        os.makedirs(tmp_dir)
    return tmp_dir


def _testdatadir(filexml: str) -> str:
    dir = os.path.join(os.path.dirname(__file__), "testdata")
    return os.path.join(dir, filexml)


def _gen_numer_faktury():
    nr = "FV"
    data_f = datetime.datetime.now().isoformat()
    return nr + data_f


def _temp_dir_f(f: str) -> str:
    t_dir = _temp_dir()
    return os.path.join(t_dir, f)


def _today():
    return datetime.datetime.now().strftime("%Y-%m-%d")


def _prepare_faktura(patt: str, faktura: str) -> tuple[str, str]:
    inpath = _testdatadir(patt)
    outpath = _temp_dir_f(faktura)
    invoice = _gen_numer_faktury()
    zmienne = {
        _DATA_WYSTAWIENIA: _today(),
        _NIP: NIP,
        _NIP_NABYWCA: NIP_NABYWCA,
        _NUMER_FAKTURY: invoice
    }
    konwertujdok(sou=inpath, dest=outpath, d=zmienne)
    return outpath, invoice


def zrob_testowa_fakture() -> str:
    _, invoice = _prepare_faktura(_FAKTURA_WZORZEC, "test_faktura.xml")
    return invoice
