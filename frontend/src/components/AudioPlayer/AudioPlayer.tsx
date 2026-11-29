import './AudioPlayer.css';
export default function AudioPlayer({ audio }: {
    audio: string;
}) {
    return <audio className="audio-player" controls preload="none" src={'data:audio/mpeg;base64,' + audio} />;
}
