from fastapi import FastAPI,HTTPException, status, Query, Header
from pydantic import  BaseModel
from typing import List, Optional
import os
import json
import requests
import random
from typing import List

app = FastAPI(title="Pokedex API de Dylan")

ARCHIVO_DB = "pokedex.json"
CLAVE_SECRETA = "24052007"


def cargar_pokedex() -> dict:

    if not os.path.exists(ARCHIVO_DB):
        return {}

    with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
        dato_texto = json.load(f)

        return {int(k): v for k, v in dato_texto.items()}

def guardar_pokedex(pokedex_actualizada: dict):
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
        json.dump(pokedex_actualizada, f, ensure_ascii=False, indent=4)

class Pokemon(BaseModel):
    id: int
    nombre: str
    tipo: List[str]
    nivel: int
    habilidad: str
    movimientos: List[str]
    ataque: int
    defensa: int

class PokemonParcial(BaseModel):
    id: int | None = None
    nombre: str | None = None
    tipo: List[str]| None = None
    nivel: int | None = None
    habilidad: str | None = None
    movimientos: List[str]| None = None
    ataque: int | None = None
    defensa: int |None = None




@app.get("/")
def leer_raiz():
    return {"mensaje": "Bienvenido a la pokedex de Dylan mi pokemon favorito es MewTwo"}


#@app.get("/pokemones")
#def obtener_todos():
#    return Pokedex

# Ejemplo de Query Parameter
@app.get("/pokemons")
def obtener_todos_los_pokemon(
        tipo: str = None,
        habilidad: str = None,
        limit: int = 5,
        offset: int = 0
):
    pokedex_real = cargar_pokedex()
    resultados = pokedex_real

    if tipo:
        tipo_existe = any(tipo.capitalize() in p["tipo"] for p in pokedex_real.values())
        if not tipo_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon de tipo {tipo.capitalize()} en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if tipo.capitalize() in p["tipo"]}

    if habilidad:
        hab_existe = any(habilidad.lower() == p["habilidad"].lower() for p in resultados.values())
        if not hab_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon con la habilidad '{habilidad}' en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if habilidad.lower() == p["habilidad"].lower()}

    if not resultados:
        mensaje_error = "No se encontraron Pokémon"
        if tipo:
            mensaje_error += f" de tipo {tipo.capitalize()}"
        if habilidad:
            mensaje_error += f" con la habilidad '{habilidad}'"
        raise HTTPException(
            status_code=404,
            detail=f"{mensaje_error} en la PokéDex..."
        )

    pokedex_a_lista = list(resultados.items())

    resultados_paginados = dict(pokedex_a_lista[offset : offset + limit])

    return {
        "total_coincidencias": len(resultados),
        "limit_pagina": limit,
        "deplazamiento": offset,
        "resultados": resultados_paginados
    }

@app.get("/pokemons/catalogo")
def obtener_catalogo_pokemon(
        tipo: str = None,
        habilidad: str = None,
        page: int = Query(default=1, description="El número de página que desea ver el usuario"),
        size: int = Query(default=3, description="Cuántos Pokémon caben por página")
):

    if page <= 0 or size <= 0:
        raise HTTPException(
            status_code=400,
            detail="Los valores de página  o tamaño  deben ser mayores a cero."
        )

    resultados = pokedex

    if tipo:
        tipo_existe = any(tipo.capitalize() in p["tipo"] for p in pokedex.values())
        if not tipo_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon de tipo {tipo.capitalize()} en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if tipo.capitalize() in p["tipo"]}

    if habilidad:
        hab_existe = any(habilidad.lower() == p["habilidad"].lower() for p in pokedex.values())
        if not hab_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon con la habilidad '{habilidad}' en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if habilidad.lower() == p["habilidad"].lower()}

    if not resultados:
        mensaje_error = "No se encontraron Pokémon"
        if tipo:
            mensaje_error += f" de tipo {tipo.capitalize()}"
        if habilidad:
            mensaje_error += f" con la habilidad '{habilidad}'"
        raise HTTPException(
            status_code=404,
            detail=f"{mensaje_error} en la PokéDex..."
        )


    pokedex_a_lista = list(resultados.items())


    start_index = (page - 1) * size
    end_index = start_index + size

    resultados_paginados = dict(pokedex_a_lista[start_index : end_index])


    return {
        "pagina_actual": page,
        "tamano_pagina": size,
        "resultado": resultados_paginados
    }

@app.post("/pokemons/{pokemon_id}", status_code=201)
def registrar_nuevo_pokemon( nuevo_pokemon: Pokemon, x_api_key: Optional[str] = Header(None)):

    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail= "Acceso denegado para registrar pokemon"
        )

    pokedex_local = cargar_pokedex()

    nuevo_id = nuevo_pokemon.id

    if nuevo_id in pokedex_local:
        raise HTTPException(status_code=400, detail=f"Ya existe un Pokemon registrado con el ID#{nuevo_id} se trata de {pokedex_local[nuevo_id]['nombre']}" )

    pokedex_local[nuevo_id] = nuevo_pokemon.model_dump(exclude={"id"})

    guardar_pokedex(pokedex_local)

    return {
        "mensaje": f"!Ya esta¡ El Pokemon con el ID#{nuevo_id} ha sido añadido a la Pokedex exitosamente",
        "datos": pokedex_local[nuevo_id]
    }

@app.put("/pokemons/{pokemon_id}")
def actualizar_pokemon_completo(pokemon_id: int, pokemon_actualizado: Pokemon):
    if pokemon_id not in pokedex:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"¡No existe ningun pokemon con el ID #{pokemon_id} en la Pokedex!")
    pokedex[pokemon_id] = pokemon_actualizado.model_dump()

    return {
        "mensaje": "Reemplazo total completado con exito.",
        "datos": pokedex[pokemon_id]
    }


@app.patch("/pokemons/{pokemon_id}")
def actualizar_pokemon_parcial(pokemon_id: int, datos_actualizados: PokemonParcial):
    # Cargar el diccionario actualizado desde el archivo
    pokedex_local = cargar_pokedex()

    # Validar si el ID no existe en el archivo
    if pokemon_id not in pokedex_local:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"¡No existe ningún Pokémon con el ID #{pokemon_id} en la Pokédex!"
        )

    datos_a_actualizar = datos_actualizados.model_dump(exclude_unset=True)

    for llave, valor in datos_a_actualizar.items():
        pokedex_local[pokemon_id][llave] = valor

    guardar_pokedex(pokedex_local)

    return {
        "mensaje": "Actualización parcial exitosa.",
        "datos": pokedex_local[pokemon_id]
    }

@app.delete("/pokemons/{pokemon_id}")
def liberar_pokemon(pokemon_id: int, x_api_key: Optional[str] = Header(None)):
    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail= "Acceso denegado para Liberar pokemon"
        )

    pokedex_local = cargar_pokedex()

    if pokemon_id not in pokedex_local:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"¡No existe ningún Pokémon con el ID #{pokemon_id} en la Pokédex!"
        )


    if pokemon_id in [1, 2, 3]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="¡No está permitido liberar a los Pokémon principales!."
        )


    pokemon_liberado = pokedex_local.pop(pokemon_id)
    guardar_pokedex(pokedex_local)
    nombre = pokemon_liberado['nombre']

    return {
        "mensaje": f"Se libre mi pequeño amigo {nombre}, Este pokemon asido liberado",
        "datos": pokemon_liberado
    }

@app.get("/investigar/{nombre}", response_model=Pokemon)
def investigar_pokemon_externo(nombre: str):
    url_externa = f"https://pokeapi.co/api/v2/pokemon/{nombre.lower()}"
    respuesta = requests.get(url_externa)

    if respuesta.status_code != status.HTTP_200_OK:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No hay info de {nombre.capitalize()} en la pokeApi"
        )

    datos = respuesta.json()

    tipos = [t["type"]["name"].capitalize() for t in datos["types"]]

    primera_habilidad = datos["abilities"][0]["ability"]["name"]

    primeros_movimientos = [m["move"]["name"] for m in datos["moves"][:4]]

    stats_dict = {s["stat"]["name"]: s["base_stat"] for s in datos["stats"]}
    ataque_base = stats_dict.get("attack", 0)
    defensa_base = stats_dict.get("defense", 0)

    # Construcción de la instancia del modelo de validación
    pokemon_externo = Pokemon(
        id=datos["id"],
        nombre=datos["name"].capitalize(),
        tipo=tipos,
        nivel=random.randint(1, 100),  
        habilidad=primera_habilidad,
        movimientos=primeros_movimientos,
        ataque=ataque_base,
        defensa=defensa_base
    )

    return pokemon_externo
