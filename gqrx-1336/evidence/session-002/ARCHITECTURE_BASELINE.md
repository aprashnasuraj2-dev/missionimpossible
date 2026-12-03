# Pinned upstream architecture audit — Session 002

Pinned source: `gqrx-sdr/gqrx@5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`.
This file separates directly observed source facts from design inference. No competing TX implementation code was copied.

## Device discovery — facts
- `CIoConfig::getDeviceList()` obtains ordinary SDR input descriptors from `osmosdr::device::find()`, removes the display `label`, escapes the remaining descriptor, and stores it for RX configuration.
- macOS has extra FUNcube audio-device discovery logic.
- This input-device list does not itself prove TX capability, channel count, stable TX identity, or that an osmosdr sink created from a loosely specified descriptor is the same physical device.

Inference: TX capability/identity needs its own fail-closed qualification; RX discovery cannot be reused as proof of safe TX selection.

## Receiver ownership and source replacement — facts
- `receiver` owns one GNU Radio top block named `gqrx`.
- `receiver::start()` starts that top block; `stop()` calls `stop()` and `wait()`.
- `set_input_device()` stops/waits the whole running graph before replacing the input.
- It disconnects the current source chain. On GNU Radio <3.8.2 it temporarily runs a dummy repeating/throttled file source to force the old device closed; on newer versions it resets the source pointer.
- It then constructs a new `osmosdr::source`, reconnects it, and restarts the top block when the receiver had been running.
- If new-source construction throws, Gqrx installs a dummy file source and then rethrows the original error.
- `set_demod()` also stops/waits the whole graph, calls `disconnect_all()`, reconnects the selected RX chain, and restarts when previously running.

Inference: current RX lifecycle is broad top-block mutation, so a TX design that assumes RX source ownership can be swapped cheaply without graph-level consequences is not qualified.

## Audio / recording / UDP — facts
- Audio output is constructed inside the receiver according to the selected build backend: custom PulseAudio sink, PortAudio sink, or GNU Radio audio sink.
- Audio WAV recording is permitted only while the receiver is running.
- Starting WAV recording constructs gain blocks and a WAV sink, locks the top block, connects both RX audio channels, then unlocks.
- Stopping WAV recording locks the graph, closes/disconnects the sink, performs an existing GNU Radio #5436 DDC-to-RX reconnect workaround, then unlocks and destroys recorder blocks.
- I/Q recording similarly creates a file sink and dynamically connects/disconnects it under the top-block lock.
- UDP audio uses the existing `audio_udp_sink` start/stop streaming methods; it does not itself replace the RF source.

Inference: recording/streaming regression tests must run across RX↔TX transitions because they share receiver graph state even when the feature does not own the RF source.

## Remote control — facts
- `RemoteControl` is a Qt object with a `QTcpServer`; default port is 7356 and default allowed host is 127.0.0.1.
- The server listens on `QHostAddress::Any`, but accepted sockets are checked against the allowed-host list.
- Multiple sockets are tracked.
- Commands are read in the Qt `readyRead()` path and dispatched to command handlers for frequency, mode, level, function and other Hamlib-compatible commands.
- MainWindow connects remote-control signals to GUI/receiver slots, including DSP, audio recording and I/Q recording.

Inference: a TX transition that performs slow driver acquisition/release synchronously on this path risks blocking the Qt event loop; an asynchronous transition worker with explicit completion semantics is safer.

## Settings / Save As — facts
- `MainWindow::saveConfig()` synchronizes the current `QSettings` object, copies the INI file to the requested destination, then immediately reloads the new file.
- `storeSession()` is a separate method that writes live frequency plus dock/input/audio/remote/IQ-tool settings.
- `saveConfig()` does not itself call `storeSession()` before copying.
- The destructor sets `configversion=4`, marks `crashed=false`, calls `storeSession()`, and syncs.
- These mechanics are consistent with the independently traced #1467 Save As/configversion/live-state issue, but #1467 remains excluded because focused PR #1471 already exists and no common TX root has been proven.

## Counterexample to over-broad architecture claims
A stable RX-only session that never switches devices, records audio, changes demodulation, or invokes remote control may run correctly even with the existing shared graph. Therefore broad graph ownership alone is not proof that every current RX path is defective; it is evidence that TX must be integrated without assuming those shared mutations are free or race-proof.

## Test implications
Software-only baseline qualification should separately exercise:
1. exact-base startup with a deterministic file source,
2. DSP start/stop,
3. remote frequency/mode/gain state,
4. WAV and I/Q recording,
5. UDP streaming,
6. live source/config change,
7. Save As state preservation,
8. clean shutdown.

Physical USRP/HackRF/Pluto ownership release and T/R turnaround remain separate hardware gates.
