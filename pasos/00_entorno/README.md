# Paso 0: entorno

Comprobamos que Python, las librerías y el acceso a Bedrock funcionan.

```powershell
python pasos/00_entorno/verificar.py
```

Tiene que terminar con `Todo bien: podés seguir con el paso 1.`

Si falla:

| Mensaje | Qué hacer |
|---|---|
| `ModuleNotFoundError` | Activá el venv y corré `pip install -r requirements.txt`. |
| `UnrecognizedClientException` o `403` | La API key venció o está mal copiada. Pedí una nueva. |
| `AccessDeniedException` sobre otro modelo | Con la key del taller solo funciona Haiku. Borrá la variable `MODELO`. |
| `Could not connect` | Revisá proxy o firewall: hace falta salida HTTPS a `bedrock-runtime.us-east-1.amazonaws.com`. |
