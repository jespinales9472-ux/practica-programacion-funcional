from functools import reduce
from typing import Any, Callable, Dict, NamedTuple, Tuple, TypeVar

T = TypeVar("T")


# 1. Estructuras inmutables
class Estudiante(NamedTuple):
    nombre: str
    parcial_1: float
    parcial_2: float
    proyecto: float


class ResultadoAcademico(NamedTuple):
    nombre: str
    nota_final: float
    estado: str
    categoria: str


NOMBRES: Tuple[str, ...] = (
    "Ana Torres",
    "Carlos Mendoza",
    "Elena Viteri",
    "Luis Zambrano",
    "María Cedeño",
    "Pedro Álava",
)
PARCIAL_1: Tuple[float, ...] = (9.0, 6.5, 8.5, 5.0, 9.5, 7.0)
PARCIAL_2: Tuple[float, ...] = (8.5, 6.0, 9.0, 5.5, 9.8, 7.2)
PROYECTO: Tuple[float, ...] = (9.5, 7.0, 9.2, 6.0, 9.6, 7.5)


def calcular_nota_final(est: Estudiante) -> float:
    return round(
        est.parcial_1 * 0.30 + est.parcial_2 * 0.30 + est.proyecto * 0.40,
        2,
    )


def clasificar_estado(nota: float, nota_minima: float = 7.0) -> str:
    return "Aprobado" if nota >= nota_minima else "Reprobado"


def asignar_categoria(nota: float) -> str:
    return (
        "Excelente" if nota >= 9.0 else
        "Muy Bueno" if nota >= 8.0 else
        "Bueno" if nota >= 7.0 else
        "Insuficiente"
    )


def construir_resultado(est: Estudiante) -> ResultadoAcademico:
    nota = calcular_nota_final(est)
    return ResultadoAcademico(
        nombre=est.nombre,
        nota_final=nota,
        estado=clasificar_estado(nota),
        categoria=asignar_categoria(nota),
    )

def crear_filtro_minimo(umbral: float) -> Callable[[ResultadoAcademico], bool]:
    return lambda res: res.nota_final >= umbral


def crear_bonificacion(
    puntos: float, tope: float = 10.0
) -> Callable[[ResultadoAcademico], ResultadoAcademico]:
    def aplicar(res: ResultadoAcademico) -> ResultadoAcademico:
        nueva_nota = round(min(res.nota_final + puntos, tope), 2)
        return ResultadoAcademico(
            nombre=res.nombre,
            nota_final=nueva_nota,
            estado=clasificar_estado(nueva_nota),
            categoria=asignar_categoria(nueva_nota),
        )
    return aplicar


def procesar_datos(
    registros: Tuple[ResultadoAcademico, ...],
    operacion: Callable[[Tuple[ResultadoAcademico, ...]], T],
) -> T:
    return operacion(registros)

es_aprobado = crear_filtro_minimo(7.0)
es_cuadro_honor = crear_filtro_minimo(9.0)
aplicar_bono_participacion = crear_bonificacion(0.5)

OPERACIONES_ESTADISTICAS: Dict[str, Callable[[Tuple[ResultadoAcademico, ...]], Any]] = {
    "promedio_curso": lambda datos: round(
        reduce(lambda acc, item: acc + item.nota_final, datos, 0.0) / len(datos), 2
    ) if datos else 0.0,
    "mejor_estudiante": lambda datos: reduce(
        lambda a, b: a if a.nota_final >= b.nota_final else b, datos
    ),
    "menor_calificacion": lambda datos: reduce(
        lambda a, b: a if a.nota_final <= b.nota_final else b, datos
    ),
}

def dar_estilo_fila(res: ResultadoAcademico) -> str:
    return (
        f"  - {res.nombre:<16} | Nota: {res.nota_final:>5.2f} "
        f"| {res.estado:<9} | {res.categoria}"
    )


def construir_bloque_reporte(
    titulo: str, registros: Tuple[ResultadoAcademico, ...]
) -> str:
    lineas = tuple(map(dar_estilo_fila, registros))
    cuerpo = "\n".join(lineas) if lineas else "  (Sin registros)"
    return f"\n{titulo}\n{'-' * 62}\n{cuerpo}"

def ejecutar_analisis() -> None:
    estudiantes: Tuple[Estudiante, ...] = tuple(
        map(
            lambda fila: Estudiante(*fila),
            zip(NOMBRES, PARCIAL_1, PARCIAL_2, PROYECTO),
        )
    )

    resultados: Tuple[ResultadoAcademico, ...] = tuple(
        map(construir_resultado, estudiantes)
    )

    aprobados = tuple(filter(es_aprobado, resultados))
    reprobados = tuple(filter(lambda r: not es_aprobado(r), resultados))
    cuadro_honor = tuple(filter(es_cuadro_honor, resultados))
    resultados_con_bono = tuple(map(aplicar_bono_participacion, resultados))
    ranking = tuple(sorted(resultados, key=lambda r: r.nota_final, reverse=True))

    promedio = procesar_datos(resultados, OPERACIONES_ESTADISTICAS["promedio_curso"])
    mejor = procesar_datos(resultados, OPERACIONES_ESTADISTICAS["mejor_estudiante"])
    menor = procesar_datos(resultados, OPERACIONES_ESTADISTICAS["menor_calificacion"])

    print("=" * 62)
    print("  FACULTAD DE CIENCIAS INFORMÁTICAS - ANÁLISIS ACADÉMICO")
    print("=" * 62)
    print(construir_bloque_reporte("1. RANKING GENERAL DE CALIFICACIONES", ranking))
    print(construir_bloque_reporte("2. ESTUDIANTES APROBADOS (>= 7.0)", aprobados))
    print(construir_bloque_reporte("3. ESTUDIANTES REPROBADOS (< 7.0)", reprobados))
    print(construir_bloque_reporte("4. CUADRO DE HONOR (>= 9.0)", cuadro_honor))
    print(
        construir_bloque_reporte(
            "5. SIMULACIÓN CON BONO +0.5 (NUEVA COPIA INMUTABLE)",
            resultados_con_bono,
        )
    )

    print("\n6. ESTADÍSTICAS GENERALES (REDUCE)")
    print("-" * 62)
    print(f"  - Total de estudiantes : {len(resultados)}")
    print(f"  - Aprobados / Reprob.  : {len(aprobados)} / {len(reprobados)}")
    print(f"  - Promedio del curso   : {promedio:.2f}")
    print(f"  - Mejor calificación   : {mejor.nombre} ({mejor.nota_final:.2f})")
    print(f"  - Menor calificación   : {menor.nombre} ({menor.nota_final:.2f})")

    print("\n7. VERIFICACIÓN DE INMUTABILIDAD")
    print("-" * 62)
    print(
        f"  - Carlos Mendoza (original intacto) : "
        f"{resultados[1].nota_final:.2f} ({resultados[1].estado})"
    )
    print(
        f"  - Carlos Mendoza (copia con bono)   : "
        f"{resultados_con_bono[1].nota_final:.2f} ({resultados_con_bono[1].estado})"
    )


if __name__ == "__main__":
    ejecutar_analisis()