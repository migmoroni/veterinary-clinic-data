-- Apenas SQL do repositório. Os dados entram por read_json_objects.
INSERT INTO entities
SELECT entity.id, entity.profile, filename FROM projection;

CREATE OR REPLACE TEMP TABLE nodes AS
SELECT p.entity.id AS owner, j.*
FROM projection p, json_tree(json_strip_nulls(to_json(p.entity))) j;

INSERT INTO references_found
SELECT owner, fullkey, value ->> '$'
FROM nodes
WHERE type = 'VARCHAR' AND (
  key IN ('taxonId', 'classificationId', 'parentNameUsageID', 'acceptedNameUsageID',
          'parentBreedId', 'parentId', 'substanceId', 'conditionId', 'organizationId',
          'placeId', 'authorityId', 'holderId', 'jurisdictionId', 'vocabularyId', 'productId')
  OR (key = 'conceptId' AND NOT contains(fullkey, '.matches['))
  OR regexp_matches(fullkey, '\.(broaderIds|parentIds|roleIds|jurisdictionIds|placeIds)\[')
);

INSERT INTO references_found
SELECT owner, fullkey || '.id', value ->> '$.id'
FROM nodes
WHERE type = 'OBJECT' AND fullkey <> '$'
  AND (value ->> '$.profile') IS NOT NULL AND (value ->> '$.id') IS NOT NULL;

INSERT INTO local_items
SELECT j.owner, j.key, item.value ->> '$.id'
FROM nodes j, json_each(j.value) item
WHERE j.key IN ('presentations', 'components', 'authorizations', 'steps', 'sources')
  AND j.type = 'ARRAY';

INSERT INTO local_refs
SELECT owner, 'sources', value ->> '$'
FROM nodes
WHERE type = 'VARCHAR' AND (
  key IN ('sourceId', 'definitionSourceId', 'nameAccordingToSourceId')
  OR regexp_matches(fullkey, '\.sourceIds\[')
  OR regexp_matches(fullkey, '\.sectionSources\.')
);

INSERT INTO local_refs
SELECT owner, 'steps', value ->> '$'
FROM nodes
WHERE type = 'VARCHAR' AND key = 'fromStepId';

INSERT INTO local_refs
SELECT coalesce(parent.value ->> '$.productId', j.owner),
       CASE WHEN j.key='componentId' THEN 'components' ELSE 'presentations' END,
       j.value ->> '$'
FROM nodes j JOIN nodes parent ON (j.owner=parent.owner AND j.parent=parent.id)
WHERE j.type='VARCHAR' AND j.key IN ('presentationId', 'componentId');

INSERT INTO local_refs
SELECT j.owner, CASE WHEN j.key='authorizationId' THEN 'authorizations' ELSE 'presentations' END,
       CASE WHEN j.type='ARRAY' THEN item.value ->> '$' ELSE j.value ->> '$' END
FROM nodes j,
     LATERAL json_each(CASE WHEN j.type='ARRAY' THEN j.value ELSE json_array(j.value) END) item
WHERE j.key IN ('presentationIds', 'authorizationId') AND j.type IN ('VARCHAR', 'ARRAY');
