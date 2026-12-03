# Documentación del sistema de la biblioteca

Esta es la documentación del sistema que lleva los préstamos de la biblioteca de la escuela. La escribí
para que quien lo mantenga después sepa qué hace y por qué. Gracias por su apoyo.

## Cómo funciona la biblioteca

La biblioteca presta sus libros a los socios inscritos. Hay algunas cosas que se cuidan siempre. Cada
socio puede tener como máximo 3 libros prestados al mismo tiempo, para que haya libros para todos.
Los préstamos duran 14 días, contados desde el día en que el socio se lleva el libro. Si el socio lo
devuelve después de la fecha límite, se le cobra una multa: por cada día de retraso son 5 pesos, pero
la multa de un libro nunca pasa de 100 pesos, aunque se haya tardado meses. Mientras un socio tenga
multas sin pagar, no puede pedir otro libro hasta que las pague; así nadie acumula deudas. Si un socio
aparta un libro, ese libro no se le presta a nadie más mientras siga apartado. Por último, los libros
de consulta, los de la sala, nunca salen de la biblioteca, ni siquiera por una hora.

Los datos se guardan en memoria usando diccionarios de Python y se pierden al cerrar el programa.

## Qué debe poder hacer el sistema

El sistema debe permitir dar de alta libros y socios, con su código o su número, y no debe aceptar dos
con el mismo. También debe permitir buscar libros por una parte del título, sin importar si se escribe
con mayúsculas o minúsculas. Cuando alguien se lleva un libro, el sistema debe registrar el préstamo de
un libro a un socio con su fecha límite. Cuando lo regresa, el sistema debe registrar la devolución de
un libro y calcular la multa si llegó tarde. Si alguien quiere reservar un libro que ahorita está en el
estante, el sistema debe permitir apartar un libro para un socio. Para el mostrador, el sistema debe
mostrar un resumen de los libros que tiene un socio y cuándo vencen. Y cuando el socio va a pagar, el
sistema debe permitir cobrar las multas pendientes de un socio.

## Cómo se usa en el mostrador

Caso de uso 1, prestar un libro: la persona del mostrador captura el número de socio y el código del
libro. El sistema revisa las reglas de la biblioteca y, si todo está en orden, registra el préstamo y
dice hasta cuándo debe regresarlo; si no, explica por qué lo rechaza.

Caso de uso 2, devolver un libro: el socio entrega el libro en el mostrador, la persona captura la
devolución y el sistema calcula si hay multa. Si la hay, la deja anotada a nombre del socio.

Caso de uso 3, apartar un libro: el socio pide que le guarden un libro que quiere llevarse después. La
persona del mostrador lo aparta a su nombre y, desde ese momento, el libro solo se le puede prestar a ese
socio.
