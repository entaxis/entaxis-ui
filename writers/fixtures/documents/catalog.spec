spec 0.1

# A page of the shop's catalog whose tables and lists are implementations of
# Tabled and Listed in a build block, which spec-document expands for ui-web
# (records/console-design.md D82): a table with a caption and a list in one
# section after its own block, then a list and a table without a caption in
# another, of fields of every kind the expansion gives a text: a text, a
# member, a natural, a decimal, a boolean, a duration, a reference, a list,
# an absent option and an unset field with a default.

use contracts::document::{Block, Document, Listed, Run, Section, Tabled}

catalog : Document {
    path = "shop/catalog"
    title = "Catalog"
    sections = [products, suppliers]
}

productsText : Run {
    text = "Every product of the shop, in the order of the catalog."
}

productsIntro : Block {
    text = [productsText]
}

products : Section {
    title = "Products"
    blocks = [productsIntro]
}

suppliers : Section {
    title = "Suppliers"
}

type Unit = Piece | Kilo

type Supplier {
    name : Text
    city : Text = "Berlin"
}

type Product {
    name : Text
    unit : Unit
    stock : Natural
    price : Decimal
    organic : Bool
    shelfLife : Duration
    supplier : Supplier
    tags : List<Text>
    note : Option<Text>
}

potter : Supplier {
    name = "Potter"
}

orchard : Supplier {
    name = "Orchard"
    city = "Hamburg"
}

mug : Product {
    name = "Mug"
    unit = Piece
    stock = 12
    price = 8.50
    organic = false
    shelfLife = 0s
    supplier = potter
    tags = ["kitchen", "glazed"]
}

apples : Product {
    name = "Apples"
    unit = Kilo
    stock = 40
    price = 2.25
    organic = true
    shelfLife = 336h
    supplier = orchard
    tags = []
    note = "Picked in the morning"
}

build {
    impl Tabled for Product {
        section = products
        title = "Products and their stock"
    }

    impl Listed for Product {
        section = products
    }

    impl Listed for Supplier {
        section = suppliers
    }

    impl Tabled for Supplier {
        section = suppliers
    }
}
