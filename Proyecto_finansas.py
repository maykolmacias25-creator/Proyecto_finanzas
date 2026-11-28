import json
import os
from datetime import date
# Esto hace que el archivo siempre se guarde junto a tu py
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA,"mis_finanzas.json")
#Lista donde guardaremos todos nuestro movimientos
#Cada movimiento sera un diccionario: {"descripcion": "comida","monto":-15.5,}
transacciones = []
# Aqui guardas tus limites. Lo puedes cambiar cuando quieras.
presupuestos = {
    "comida": 100000,
    "transporte": 50000,
    "vivienda": 600000
}

categorias_validas = [
    "comida",
    "gasolina",
    "arriendo",
    "deudas",
    "ocio",
    "sueldo",
    "ventas",
    "otros"

]

def formato_moneda(monto):
    numero = f"{abs(monto):,.0f}".replace(",",".")
    if monto < 0:
        return f"-${numero}"
    return f"${numero}" 

def guardar_datos():
    """ Guarda la lista en el archivo """
    with open(ARCHIVO, "w") as archivo:
        json.dump(transacciones, archivo)
    print("💾 Guardados!")

def cargar_datos():
    """ Carga los datos si el archivos existe """
    global transacciones
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            transacciones = json.load(archivo)
    except FileNotFoundError:
        transacciones = []
    except json.JSONDecodeError:
        print("❌ El archivo esta corrupto")
        transacciones = []
        print(f"📂 Se cargaron {len(transacciones)}, movimientos guardados.")
    except FileNotFoundError:
        print("📂 No habia archivos, empesamos de cero.")
        transacciones = []

def agregar_transaccion(descripcion, monto, categoria):
    hoy = str(date.today()) #Esto pone la fecha automatica , ej:2026-11-21
    """Añade un movimiento a la lista"""
    movimiento = {
        "descripcion": descripcion,
        "monto": monto,
        "categoria": categoria,
        "fecha": hoy
    }
    transacciones.append(movimiento)
    print(f"✅ '{descripcion}' ha sido registrado con {formato_moneda(monto)} en {categoria}")
    guardar_datos()

def mostrar_resumen():
    print("\n --- 📋RESUMEN DE MOVIMIENTOS ---")
    if not transacciones:
        print("Todavia no tiene movimietos")
        return

    print("\n---------------------------------------")
    print(f"{'INGRESOS': ^15} | {'': ^15} | {'': ^12} | {'': ^15}")
    print("---------------------------------------")
    
    # ^ = CENTRADO. Antes teniamos < a la izquierda, ahora ^ en el centro
    print(f"{'CATEGORIA': ^15} | {'VALOR': ^15} | {'FECHA': ^12} | {'DESCRIPCION': ^15}")
    print("-" * 65)

    ingresos = [t for t in transacciones if t ['monto'] >0]
    egresos = [ t for t in transacciones if t ['monto'] <0]

    for t in ingresos:
        print(f"{t['categoria']: <15} | {formato_moneda(t['monto']): >15} | {t['fecha']: <12} | {t['descripcion']: <15}")
    print("---------------------------------------")
    print(f"{'ENGRESOS': ^15} | {'': ^15} | {'': ^12} | {'': ^15}")
    print("---------------------------------------")

    for t in egresos:
        print(f"{t['categoria']: <15} | {formato_moneda(t['monto']): >15} | {t['fecha']: <12} | {t['descripcion']: <15}")

    print("-" * 65)

    total = sum(t['monto'] for t in transacciones)
    print(f"{'SALDO ACTUAL': <15} | {formato_moneda(total): >15} | {'': <12} | {'': <15}")
    print("-" *65)

def mostrar_gastos_por_categoria():
    total_ingresos = sum(t['monto'] for t in transacciones if t['monto'] > 0)
    total_gastos = sum(t['monto'] for t in transacciones if t['monto'] < 0)
    
    print("\n--- 📊 RESUMEN GENERAL ---")
    # Esta es la tabla que pediste: Columna 1 = Concepto, Columna 2 = Valor
    # :<20 = 20 espacios a la izquierda, :>15 = 15 espacios a la derecha, así queda alineado
    print("\n")
    print(f"{'CONCEPTO':<20} | {'VALOR':>15}")
    print("-" * 38)
    print(f"{'Total que entró':<20} | {formato_moneda(total_ingresos):>15}")
    print(f"{'Total que salió':<20} | {formato_moneda(total_gastos):>15}")
    print(f"{'Te quedó':<20} | {formato_moneda(total_ingresos + total_gastos):>15}")
    print("-" * 38)

    print("\n--- 🥇 ¿EN QUÉ GASTO MÁS? (Ordenado de mayor a menor) ---")
    print("\n")
    print(f"{'CATEGORÍA':<20} | {'GASTO':>15}")
    print("-" * 38)

    # Aquí ordenamos: sorted() con key = el total, reverse=True = de mayor a menor
    gastos_por_cat = {}
    for t in transacciones:
        if t['monto'] < 0:
            cat = t['categoria']
            gastos_por_cat[cat] = gastos_por_cat.get(cat, 0) + t['monto']

    # Ordenar de mayor gasto a menor gasto
    ordenados = sorted(gastos_por_cat.items(), key=lambda x: x[1])

    for categoria, total in ordenados:
        print(f"{categoria:<20} | {formato_moneda(total):>15}")
        if categoria in presupuestos:
            limite = presupuestos[categoria]
            falta = limite + total
            if falta >= 0:
                print(f"{'  -> Presupuesto':<20} | {formato_moneda(limite):>15} ✅ Te quedan {formato_moneda(falta)}")
            else:
                print(f"{'  -> Presupuesto':<20} | {formato_moneda(limite):>15} 🚨 Te pasaste")
    print("-" * 38)

def limpiar_lista(lista):
    # Pedimos la confirmacion al usuario
    confirmar = input("¿Seguro que quieres borrar TODO? Escribe SI para confirmar:")

    #Convertimos a minuscula para que acepte "SI", "si" o "si"
    if confirmar.lower() == "si":
        lista.clear()
        print("✅ Lista limpiada. Empezamos de cero.")
        guardar_datos()

    else:
        print("Ok, no se borro nada.")

def pedir_monto():
    while True:
        try:
            monto = float(input("Monto: "))
            if monto <= 0:
                print("❌ El monto debe ser mayor que cero.")
                continue

            return monto
        except ValueError:
            print("❌ Deves ingresar un numero valido.")

def pedir_categoria():
    while True: 
        categoria = input("Categoria:").lower()

        if categoria in categorias_validas:
            return categoria

        print("❌ Categoria no validad.")
        print("Categorias disponibles")

        for cat in categorias_validas:
            print("-", cat)

# --- Bucle Principal del Programa ---
def menu():
    while True:
        print("\n--- MI APP DE FINANZAS ---")
        print("1. Añadir Ingreso (+)")
        print("2. Añadir Gasto (-)")
        print("3. Ver Resumen")
        print("4. Ver Gastos por Categoria")
        print("5. Limpiar Lista")
        print("6. Salir")

        opcion = input("Selecciona una opcion : ")

        if opcion == "1":
            desc = input("Descripcion del ingreso :")
            monto = pedir_monto()
            categoria = pedir_categoria()
            agregar_transaccion(desc, monto, categoria)

        elif opcion == "2":
            desc = input("Descripcion del gasto:")
            monto = pedir_monto()
            #El gasto debe ser negativo, asi que lo ponemos el signo menos
            categoria = pedir_categoria()
            agregar_transaccion(desc, -monto, categoria)

        elif opcion =="3":
            mostrar_resumen()

        elif opcion == "4":
            mostrar_gastos_por_categoria()

        elif opcion == "5":
            limpiar_lista(transacciones)

        elif opcion =="6":
            print("¡Hasta luego!")
            break

        else:
            print("❌ Opcion no valida, intente de nuevo.")

#Arrancomos el programa
if __name__ =="__main__":
    cargar_datos()
    menu()