**QR-Based Smart Cloakroom Management System**

A Flask-based web application that manages cloakroom storage using QR codes and token-based retrieval. The system generates a unique token and QR code for every stored item, enabling quick and secure retrieval through a simple web interface.

Features

Store items with customer name and item description

Automatically generate unique token and QR code

QR-based retrieval system for quick item collection

Admin dashboard to view all records

Search items by name, token, or description

Filter records by stored or retrieved items

Automatic timestamp recording for check-in and check-out

Option to delete records from the admin panel

Technologies Used

Python

Flask

SQLite

HTML

CSS

QR Code Library (qrcode)

How It Works
1. Store Item

User enters name and item description

System generates a unique token

A QR code is created containing the retrieval link

Data is saved in the SQLite database

2. Retrieve Item

QR code is scanned

System opens the retrieve page

Item details are shown

Time-out timestamp is recorded

3. Admin Dashboard

Admin can:

View all stored items

Search records

Filter by status

Delete entries
