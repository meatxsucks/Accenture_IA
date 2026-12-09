from pydantic import BaseModel, Field


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta del usuario, en lenguaje natural.",
        examples=["Cual fue el cumplimiento del servicio 506 en la punta manana?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta.")
    fuentes: list[str] = Field(
        description="Tablas que la respaldan; vacia si no hay."
    )


class Cumplimiento(BaseModel):
    servicio: str = Field(description="Codigo del servicio")
    sentido: str = Field(description="Sentido del recorrido: ida o regreso.")
    franja: str = Field(description="Franja horaria, por ejemplo punta_manana.")
    porcentaje: float | None = Field(
        description="Salidas observadas sobre programadas, en %; vacio si no hay datos."
    )
    fuentes: list[str] = Field(
        description="Tablas de las que sale el calculo; vacia si no hay."
    )
