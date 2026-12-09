import { HeadAudio } from "./headaudio/headaudio.min.mjs";

export async function initialiseerLipsync(head) {
    let lipsync = null;
    let verbondenNode = null;
    let actieveContext = null;

    const geladenContexts = new WeakSet();

    const origineleStreamStart = head.streamStart.bind(head);
    const vorigeUpdate = head.opt.update;

    // TalkingHead kan zelf audioverbindingen verwijderen.
    function verbreekVerbinding() {
        if (verbondenNode && lipsync) {
            try {
                verbondenNode.disconnect(lipsync);
            } catch (error) {
                if (error.name !== "InvalidAccessError") {
                    console.warn("[HeadAudio] Disconnect:", error);
                }
            }
        }

        verbondenNode = null;
    }

    head.opt.update = dt => {
        vorigeUpdate?.(dt);
        lipsync?.update(dt);
    };

    head.streamStart = async (...args) => {
        const resultaat = await origineleStreamStart(...args);

        try {
            const node = head.streamWorkletNode;

            if (!node) {
                console.warn("[HeadAudio] Geen streaming-worklet gevonden");
                return resultaat;
            }

            const context = node.context;

            // Verwijder de oude verbinding veilig.
            verbreekVerbinding();

            // Maak alleen een nieuwe analyser als de AudioContext verandert.
            if (!lipsync || actieveContext !== context) {
                lipsync = null;

                if (!geladenContexts.has(context)) {
                    await context.audioWorklet.addModule(
                        new URL(
                            "./headaudio/headworklet.min.mjs",
                            import.meta.url
                        ).href
                    );

                    geladenContexts.add(context);
                }

                const nieuweLipsync = new HeadAudio(context, {
                    processorOptions: {
                        visemeEventsEnabled: true,
                        vadEventsEnabled: true
                    },
                    parameterData: {
                        vadMode: 1,
                        vadGateActiveDb: -50,
                        vadGateInactiveDb: -60,
                        silMode: 0
                    }
                });

                await nieuweLipsync.loadModel(
                    new URL(
                        "./headaudio/model-en-mixed.bin",
                        import.meta.url
                    ).href
                );

                nieuweLipsync.onvalue = (key, value) => {
                    const morph = head.mtAvatar[key];

                    if (morph) {
                        morph.newvalue = value;
                        morph.needsUpdate = true;
                    }
                };

                nieuweLipsync.onprocessorerror = error => {
                    console.error("[HeadAudio]", error);
                };

                lipsync = nieuweLipsync;
                actieveContext = context;

                console.log("[HeadAudio] Model geladen");
            }

            // Verbind HeadAudio bij iedere nieuwe stream.
            node.connect(lipsync);
            verbondenNode = node;

            console.log("[HeadAudio] Lipsync verbonden");

        } catch (error) {
            console.error("[HeadAudio] Lipsync mislukt:", error);
        }

        return resultaat;
    };

    console.log("[HeadAudio] Streamingintegratie voorbereid");
}