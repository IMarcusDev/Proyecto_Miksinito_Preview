/** Presentación de los servicios en la pantalla de estado, agrupados por dominio. */
import {
  ChartColumn,
  Cherry,
  Disc3,
  IdCard,
  Joystick,
  ScrollText,
  Spade,
  WalletCards,
} from 'lucide-vue-next'
import type { Component } from 'vue'

export interface DescripcionServicio {
  id: string
  nombre: string
  funcion: string
  icono: Component
}

export interface GrupoServicios {
  titulo: string
  servicios: DescripcionServicio[]
}

export const GRUPOS_SERVICIOS: GrupoServicios[] = [
  {
    titulo: 'Cuentas y juego',
    servicios: [
      {
        id: 'ms-usuarios',
        nombre: 'Usuarios y billetera',
        funcion: 'Registro, inicio de sesión, saldo y movimientos de fichas',
        icono: WalletCards,
      },
      {
        id: 'ms-orquestador',
        nombre: 'Orquestador de juegos',
        funcion: 'Sesiones de juego, partidas y apuestas',
        icono: Joystick,
      },
    ],
  },
  {
    titulo: 'Mesas',
    servicios: [
      {
        id: 'ms-tragamonedas',
        nombre: 'Tragamonedas',
        funcion: 'Tres rodillos y tabla de pagos',
        icono: Cherry,
      },
      {
        id: 'ms-ruleta',
        nombre: 'Ruleta europea',
        funcion: 'Números del 0 al 36, apuestas internas y externas',
        icono: Disc3,
      },
      {
        id: 'ms-blackjack',
        nombre: 'Blackjack',
        funcion: 'Una mano contra la banca',
        icono: Spade,
      },
    ],
  },
  {
    titulo: 'Cumplimiento',
    servicios: [
      {
        id: 'ms-auditoria',
        nombre: 'Auditoría',
        funcion: 'Bitácora inalterable de operaciones críticas',
        icono: ScrollText,
      },
      {
        id: 'ms-estadisticas',
        nombre: 'Estadísticas',
        funcion: 'Resúmenes de actividad y reportes',
        icono: ChartColumn,
      },
    ],
  },
  {
    titulo: 'Servicios externos simulados',
    servicios: [
      {
        id: 'mock-identidad',
        nombre: 'Verificación de identidad',
        funcion: 'Consulta de cédula y fecha de nacimiento',
        icono: IdCard,
      },
    ],
  },
]

export const TOTAL_SERVICIOS = GRUPOS_SERVICIOS.reduce((total, g) => total + g.servicios.length, 0)
