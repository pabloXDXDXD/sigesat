# UI Layout Renovation - Spec

## Requirements

### R1: Sidebar claro
- Fondo blanco, borde derecho sutil
- Iconos SVG inline (Lucide-style) junto a texto
- Link activo: fondo negro (#09090b), texto blanco, border-radius 8px
- Hover: fondo gris suave (#f4f4f5)

### R2: Sidebar colapsable
- Toggle via boton en topbar
- Estado colapsado: rail de 60px, solo iconos cuadrados 40x40px centrados
- Tooltip al hover en modo colapsado
- Estado persistido en localStorage

### R3: Topbar
- Fondo blanco, sin borde inferior
- Izquierda: toggle button + breadcrumb (SIGESAT / Seccion)
- Derecha: nombre de usuario + icono logout
- Sticky, z-index mayor que sidebar

### R4: Sidebar posicionamiento
- Full-height (top: 0 a bottom: 0)
- Padding-top interno de 56px antes de los links
- Topbar tapa al sidebar (z-index mayor)

### R5: Flash messages
- Toasts posicionados fixed arriba-derecha
- Animacion slide-in desde la derecha

### R6: Login sin chrome
- Sin navbar ni sidebar cuando no autenticado
- Formulario centrado en pantalla completa

### R7: Cero flash al cargar
- Sidebar invisible al inicio (visibility: hidden)
- JS aplica estado colapsado antes de hacer visible
- Transiciones activadas por JS con rAF
