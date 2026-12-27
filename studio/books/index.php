<?php
/* sparkstudiosai.com/books (the address on Maya's video end card) opens the AI Books page. */
header('Location: ../books.php' . (($_SERVER['QUERY_STRING'] ?? '') !== '' ? '?' . $_SERVER['QUERY_STRING'] : ''), true, 301);
