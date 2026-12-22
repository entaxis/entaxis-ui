---
summary: The parts of a machine, one at a time; the part in the middle, the parts it needs before it and the parts that need it after it, each a link that puts that part in the middle, and a menu that chooses one.
args:
  parts: List<bench::Part>
  link: Text = "#neighbours.body.map.parts.{id}.part"
---
<SiteShell id="neighbours">
  <PageMain id="body">
    <Panel id="map">
      <PanelHeader id="head">
        <Subheading id="title">Parts</Subheading>
        <Menu id="choose" label="Select a part">
          <Each of={parts} as="p">
            <TextLink key={p.id} id="part" href={link(id: p.id)}>{p.name}</TextLink>
          </Each>
        </Menu>
      </PanelHeader>
      <Views id="parts">
        <Each of={parts} as="p">
          <View key={p.id} id="part">
            <Hub id="hub">
              <HubBefore id="needs">
                <Label id="caption">Needs</Label>
                <HubNodes id="nodes" label="Needs">
                  <Each of={p.needs} as="n">
                    <HubNode key={n.id} id="need">
                      <Image id="icon" source="bench::cog" decorative={true} variant="kit-icon"/>
                      <TextLink id="name" href={link(id: n.id)}>{n.name}</TextLink>
                    </HubNode>
                  </Each>
                </HubNodes>
              </HubBefore>
              <HubCenter id="center">
                <Image id="icon" source="bench::cog" decorative={true} variant="kit-icon"/>
                <Paragraph id="name">{p.name}</Paragraph>
              </HubCenter>
              <HubAfter id="users">
                <Label id="caption">Needed by</Label>
                <HubNodes id="nodes" label="Needed by">
                  <Each of={parts} as="u">
                    <If test={count(u.needs, p) > 0}>
                      <HubNode key={u.id} id="user">
                        <Image id="icon" source="bench::cog" decorative={true} variant="kit-icon"/>
                        <TextLink id="name" href={link(id: u.id)}>{u.name}</TextLink>
                      </HubNode>
                    </If>
                  </Each>
                </HubNodes>
              </HubAfter>
            </Hub>
          </View>
        </Each>
      </Views>
    </Panel>
  </PageMain>
</SiteShell>
