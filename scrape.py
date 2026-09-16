import base64
import re

import pandas as pd
import requests
from bs4 import BeautifulSoup as bs

r = requests.get("https://books.toscrape.com/index.html")

if r.status_code == 200:
    print("Success")
elif r.status_code == 404:
    print("Not Found")
else:
    print("err")

books_data = []
for i in range(1, 2):
    url = f"https://books.toscrape.com/catalogue/page-{i}.html"
    soup = bs(requests.get(url).text, "html.parser")
    all_books = soup.find_all("article", class_="product_pod")

    for book in all_books:
        href = book.find("h3").find("a")["href"]
        title = book.find("h3").find("a")["title"]
        
        book_url = "https://books.toscrape.com/catalogue/" + href
        print(book_url)

        response = requests.get(book_url)
        response.encoding = "utf-8"

        book_soup = bs(response.text, "html.parser")

        price = book_soup.find("p", class_="price_color").string[2:]
        print(price)

        rating = book_soup.find("p", class_="star-rating")["class"][1]
        print(rating)
        
        breadcrumb = (
            book_soup.find("ul", class_="breadcrumb").find_all("li")[2].find("a").string
        )
        print(breadcrumb)
        
        stock_availability = book_soup.find(
            "p", class_="instock availability"
        ).get_text(strip=True)
        print(stock_availability)
        
        available = re.search(r"\((\d+) available\)", stock_availability).group(1)

        print(available)
        
        description = book_soup.find("div", id="product_description")
        if description:
            description_text = description.find_next("p").string
            print(description)
        else:
            description_text = ""

        image_object = book_soup.find("div", id="product_gallery").find("img")
        print(image_object)
        
        image_alt = image_object["alt"]
        image_source = image_object["src"]
        print(image_alt)
        print(image_source)
        
        image_source = "https://books.toscrape.com" + image_source[5:]
        image_response = requests.get(image_source)
        
        image_base64 = base64.b64encode(image_response.content).decode("utf-8")
        
        books_data.append(
            {
                "url": book_url,
                "title": title,
                "price": price,
                "rating": rating,
                "category": breadcrumb,
                "stock": stock_availability,
                "available_number": available,
                "description": description_text,
                "book_cover": image_base64,
                "image_url": image_source,
                "cover_description": image_alt,
            }
        )

df = pd.DataFrame(books_data)
df.to_csv("./data/books.csv", index=False)
