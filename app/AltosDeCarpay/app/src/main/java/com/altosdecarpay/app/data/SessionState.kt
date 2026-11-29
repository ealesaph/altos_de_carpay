package com.altosdecarpay.app.data

import com.altosdecarpay.app.data.model.PerfilResponse
import com.altosdecarpay.app.data.model.UsuarioInfo

object SessionState {
    val sesionExpirada = kotlinx.coroutines.flow.MutableStateFlow(false)

    var currentUser: PerfilResponse? = null
    var userInfo: UsuarioInfo? = null

    val isAdmin: Boolean get() = userInfo?.rol == "Admin"
    val isCliente: Boolean get() = userInfo?.rol == "Cliente"
    val userName: String get() = currentUser?.nombre ?: userInfo?.nombre ?: ""

    fun clear() {
        currentUser = null
        userInfo = null
    }
}
