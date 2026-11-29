package com.altosdecarpay.app.ui.utils

import java.time.LocalDate

object ReglasArriendo {
    data class Bloque(val nombre: String, val desde: Int, val hasta: Int)

    val bloques = listOf(Bloque("Diurno", 13, 18), Bloque("Vespertino", 19, 24))

    const val ANTICIPO_PORCENTAJE = 30

    private fun hh(hora: Int) = "%02d:00".format(hora % 24)

    val textoBloques: String get() = bloques.joinToString(" y ") { "${it.nombre.lowercase()} ${hh(it.desde)}–${hh(it.hasta)}" }

    fun horasDeInicio(bloque: Bloque): List<Int> = (bloque.desde until bloque.hasta).toList()

    fun bloqueDe(horaInicio: Int): Bloque? = bloques.firstOrNull { horaInicio >= it.desde && horaInicio < it.hasta }

    fun maximoHoras(horaInicio: Int): Int = bloqueDe(horaInicio)?.let { it.hasta - horaInicio } ?: 0

    fun textoHora(hora: Int): String = hh(hora)

    fun horaTermino(horaInicio: Int, horas: Int): String = hh(horaInicio + horas)

    fun fechaMinima(hoy: LocalDate = LocalDate.now()): LocalDate = hoy.plusDays(1)

    fun anticipoEstimado(total: Long): Long = (total * ANTICIPO_PORCENTAJE + 50) / 100
}
