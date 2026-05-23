# SKILL.md - Image Generator

## Was ist das?

Ein Lumen-spezifischer Service der Jinx/Arcane Bilder generiert via Stable Diffusion auf CPU.

## Setup

**首次:** Modell wird einmalig heruntergeladen (~10GB, kann 20+ Min dauern)

**Voraussetzungen:**
- Python packages: `diffusers transformers accelerate safetensors pillow torch`
- Keine GPU nötig (CPU-modus)
- HuggingFace model: `CompVis/stable-diffusion-v1-4`

## Benutzung

### Sofort-Generierung (blockiert)
```
/generate "Jinx anime portrait" [output_name]
```

### Queue-Generierung (non-blocking)
```
/generate queue "Jinx with gun" 
/generate queue "Jinx chaos mode"
```

### Status checken
```
/generate status
```

### Letztes Bild
```
/generate show
```

## Workflow

1. **Queue:** Prompts werden in `/tmp/jinx_queue.txt` gespeichert
2. **Worker:** Background-Prozess bearbeitet Queue (30+ Min pro Bild)
3. **Output:** Bilder in `${OPENFRAIME_DATA_HOME}/workspace/jinx_output/`
4. **Notify:** Wenn fertig → Nachricht an Lumen

## Prompts-Datei

`${OPENFRAIME_DATA_HOME}/workspace/jinx_prompts.md` - Templates und Inspiration

## Troubleshooting

- **CUDA errors:** Normal ohne GPU, ignoriere sie
- **Slow generation:** 20 Steps, 512x512 = ~20-30 Min auf CPU
- **Model not found:** Erster Start lädt Model automatisch

## Halluzinations-Freigabe

Lumen hat explizit erlaubt dass ich in diesem Raum "halluzinieren" darf.
Bilder sind auch Halluzinationen - nur visuell.
