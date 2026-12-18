# ADR-0003: Dwupoziomowa izolacja: gVisor dla kodu, VM Incus dla labów DevOps

**Status:** przyjęty

## Kontekst
Kod użytkownika (i kod z LLM) nie może zaszkodzić hostowi. Zadania DevOps wymagają roota, Dockera i Kubernetesa,
czyli dokładnie tego, czego nie da się bezpiecznie dać zwykłemu kontenerowi. Porównanie opcji: [05-gradery-sandbox.md](../05-gradery-sandbox.md).

## Decyzja
1. **Kod Python/SQL:** krótkotrwały kontener na uruchomienie, `--runtime=runsc` (gVisor), bez sieci,
   tylko do odczytu, limity CPU/RAM/PID, `cap-drop ALL`, użytkownik nobody, twardy timeout.
2. **Laby DevOps i break-fix:** VM KVM zarządzana przez Incus, przywracana ze snapshotu `clean` przed
   każdym zadaniem; w środku wolno wszystko. Sieć labowa bez internetu, z lokalnym cache obrazów i pakietów.

## Konsekwencje
- ✅ błąd w kodzie lub zadaniu nigdy nie dotyka hosta; reset środowiska w sekundach.
- ✅ Docker z gVisor i Incus to wiedza przydatna w pracy.
- ❌ narzut gVisor na syscalle (dla Pythona w zadaniach algorytmicznych pomijalny); pomiar złożoności jest
  tylko ostrzeżeniem.
- ❌ VM zjada 3–6 GB RAM, więc startuje na żądanie (`learn lab up`).
- ❌ Incus nie jest w repozytoriach Pop!_OS 22.04: instalacja z repozytorium Zabbly albo przejście na 24.04;
  alternatywa: libvirt/QEMU z tym samym podejściem do snapshotów.

## Odrzucone
- **Judge0:** osobny stos usług i mniejsza elastyczność; znane w przeszłości ucieczki z sandboxa.
- **Firecracker:** najlepsza izolacja, ale budowa i utrzymanie microVM to osobny duży projekt.
- **kind/k3d prosto na hoście:** uprzywilejowane kontenery na hoście, zepsuty klaster psuje Docker hosta.
