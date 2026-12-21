// Plays the ReviveAero startup chime once. Loaded through a Loader so the
// greeter still works when QtMultimedia is missing. GPL-3.0-or-later.
import QtQuick
import QtMultimedia

Item {
    property url source
    MediaPlayer {
        id: player
        source: parent.source
        audioOutput: AudioOutput { volume: 0.7 }
    }
    onSourceChanged: if (source.toString().length) player.play()
}
