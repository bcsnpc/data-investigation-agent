-- Owner approved 2026-12-02. Apply only to the platform investigator database.
-- Run as the existing platform database owner. No grants to estate databases.
-- Fixed existing mailbox schema verified from native metadata.
CREATE OR REPLACE FUNCTION dia_web.send_worker_reply(question_key text, reply_body text)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog
AS $$
DECLARE parsed jsonb; retained text;
BEGIN
  IF question_key IS NULL OR reply_body IS NULL OR question_key !~ '^[0-9a-f]{64}$' OR octet_length(reply_body) > 24000 THEN
    RAISE EXCEPTION 'DEMO_REPLY_BOUND';
  END IF;
  parsed := reply_body::jsonb;
  IF jsonb_typeof(parsed) <> 'object'
     OR (SELECT count(*) FROM jsonb_object_keys(parsed)) <> 2
     OR parsed->>'question_key' IS DISTINCT FROM question_key
     OR jsonb_typeof(parsed->'text') IS DISTINCT FROM 'string'
     OR length(parsed->>'text') NOT BETWEEN 1 AND 4000 THEN
    RAISE EXCEPTION 'DEMO_REPLY_BINDING';
  END IF;
  INSERT INTO dia_state.state_documents(namespace,identity,revision,body,body_hash)
    VALUES ('demo_investigation_replies_v1',question_key,0,reply_body,
            encode(sha256(convert_to(reply_body,'UTF8')),'hex'))
    ON CONFLICT(namespace,identity) DO NOTHING;
  SELECT body INTO retained FROM dia_state.state_documents
    WHERE namespace='demo_investigation_replies_v1' AND identity=question_key;
  IF retained::jsonb IS DISTINCT FROM parsed THEN
    RAISE EXCEPTION 'DEMO_REPLY_ALREADY_RECORDED';
  END IF;
END;
$$;
REVOKE ALL ON FUNCTION dia_web.send_worker_reply(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION dia_web.send_worker_reply(text,text) TO "id-dia-demo-web";
-- Revoke: REVOKE EXECUTE ... FROM "<web-mi-role>";
-- Remove: DROP FUNCTION dia_web.send_worker_reply(text,text);
