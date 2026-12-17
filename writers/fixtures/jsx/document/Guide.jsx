---
summary: A static guide in the kinds of a document's blocks, which ui-web renders without script.
---
<Stack id="guide">
  <SectionHeading id="title" level={1}>Shop guide</SectionHeading>
  <Paragraph id="intro">How the shop writes its catalog.</Paragraph>
  <SectionHeading id="catalog" level={2}>Catalog</SectionHeading>
  <BulletList id="kinds">
    <Item id="fruit">Fruit</Item>
    <Item id="bread">Bread</Item>
    <Item id="cheese">Cheese</Item>
  </BulletList>
  <SectionHeading id="products" level={3}>Products</SectionHeading>
  <DataTable id="table">
    <TableCaption id="caption">Products and their prices</TableCaption>
    <TableRow id="head">
      <TableHeader id="name">Product</TableHeader>
      <TableHeader id="price">Price</TableHeader>
    </TableRow>
    <TableRow id="apple">
      <TableHeader id="name">Apple</TableHeader>
      <TableCell id="price">2 per kilo</TableCell>
    </TableRow>
    <TableRow id="rye">
      <TableHeader id="name">Rye bread</TableHeader>
      <TableCell id="price">4 per loaf</TableCell>
    </TableRow>
  </DataTable>
  <SectionHeading id="prices" level={4}>Prices</SectionHeading>
  <NumberedList id="steps">
    <Item id="weigh">Weigh the goods</Item>
    <Item id="price">Price them by weight</Item>
  </NumberedList>
  <SectionHeading id="taxes" level={5}>Taxes</SectionHeading>
  <Quotation id="rule">Every price includes the tax of the day it is paid.</Quotation>
  <SectionHeading id="rounding" level={6}>Rounding</SectionHeading>
  <Paragraph id="check-note">Check the catalog before it is published:</Paragraph>
  <Code id="check" language="shell">spec check catalog</Code>
</Stack>
