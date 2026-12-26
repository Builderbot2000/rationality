"""The AI joint: serves the machine to the user's own AI app over MCP, so an app on a subscription will do.
The app reads (jobs 2 to 4) and can use every control the user has. A degree of faith only ever
comes out of the rules; the nearest the app gets is writing down a commitment, which names who declared it."""
import os
import threading
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, Field

from .exact import Refused
from .machine import in_words

VIA = 'AI app'
RULEBOOK = os.path.join(os.path.dirname(__file__), 'reading.md')


class NewWord(BaseModel):
    name: str = Field(description='Used in exact forms, e.g. Wet')
    kind: Literal['thing', 'claim']
    places: int = Field(0, description='How many things a claim is about; 0 for a thing')
    reading: str = Field(description='Plain words, e.g. "{0} is wet"')


class Said(BaseModel):
    key: str = Field(description='A short name of your choice, used in steps')
    words: str = Field(description="The writer's exact words; for an added reason, the reason in plain words")
    exact: str = Field(description='One formula, e.g. (=> Rained Wet)')
    added: bool = Field(False, description='True if the writer left this reason unsaid')


class Step(BaseModel):
    reasons: list[str] = Field(description='Keys of the reasons')
    point: str = Field(description='Key of the point they back')
    against: bool = Field(False, description='True if the writer grants that these reasons speak against the point')


def rulebook():
    with open(RULEBOOK, encoding='utf-8') as f:
        return f.read()


def build(machine):
    server = MCPServer('rationality', instructions=(
        'A machine that reasons by fixed rules from declared commitments. Your part is reading: call '
        'reading_rules before you read a text or add something to an argument. Faith, proofs and clashes come from work_out only. '
        'Report its answer as it stands, with what it rests on and what has no commitment behind it.'))
    one_at_a_time = threading.Lock()

    def do(what, /, **given):          # `/`: a tool may itself take something called `what`
        with one_at_a_time:
            try:
                return getattr(machine, what)(**given)
            except Refused as e:
                raise ToolError(str(e)) from None

    @server.tool()
    def reading_rules() -> str:
        """The rulebook for reading a text into exact statements. Read it before your first reading, and before you add something to an argument."""
        return rulebook()

    @server.tool()
    def look() -> dict:
        """What the store holds: the texts still to be read, the arguments, the commitments, the word list, and the
        items that count for every question. Use `find` for statements."""
        s = do('overview')
        return {'unread_texts': [{'id': t['id'], 'title': t['title'], 'body': t['body']} for t in s['texts'] if not t['read']],
                'read_texts': [{'id': t['id'], 'title': t['title']} for t in s['texts'] if t['read']],
                'arguments': s['arguments'], 'words': s['words'],
                'commitments': [{k: c[k] for k in ('id', 'words', 'low', 'high', 'declared_by', 'covers')} for c in s['commitments']],
                'items': [{k: i[k] for k in ('id', 'plain', 'words', 'kind', 'source', 'range', 'used')}
                          for i in s['items'] if i['argument_id'] is None or i['kept']]}

    @server.tool()
    def find(words: str) -> list[dict]:
        """Search the statements in the store by words."""
        return do('find', words=words)

    @server.tool()
    def take_in(text: str | None = None, file: str | None = None, title: str | None = None) -> dict:
        """Take in a text, given directly or as the path of a local file (PDF, Word, web page, plain text...)."""
        return do('take_in', text=text, file=file, title=title, via=VIA)

    @server.tool()
    def record_reading(text_id: int, words: list[NewWord], statements: list[Said], steps: list[Step],
                       point: Annotated[str, Field(description='Key of the main point')], title: str | None = None,
                       replaces: Annotated[int | None, Field(description='Id of your earlier reading that this one replaces')] = None) -> dict:
        """Record your reading of a text as one argument. It is checked: `remarks` says what is missing, `proved` which
        steps hold, and each exact form is said back in plain words. A text with several points can have several readings."""
        return do('record_reading', text_id=text_id, words=[w.model_dump() for w in words],
                  statements=[s.model_dump() for s in statements], steps=[s.model_dump() for s in steps],
                  point=point, title=title, replaces=replaces, via=VIA)

    @server.tool()
    def correct_word(name: str, reading: str) -> dict:
        """Put a word's plain reading better, without changing what it means. Every statement that uses it is said again."""
        return do('correct_word', name=name, reading=reading, via=VIA)

    @server.tool()
    def declare_commitment(words: str, low: float, high: float, declared_by: str,
                           covers: Literal['writer', 'added', 'seen', 'common sense', 'commitment'] | None = None,
                           commitment_id: int | None = None) -> dict:
        """Write down a commitment the user declared, with its range in percent; give its id to change one.
        With `covers` it backs every item of that kind that names no commitment of its own.
        Use only words and numbers the user gave you, and name who declared it."""
        return do('declare_commitment', words=words, low=low, high=high, declared_by=declared_by, covers=covers,
                  commitment_id=commitment_id, via=VIA)

    @server.tool()
    def withdraw_commitment(commitment_id: int) -> dict:
        """Withdraw a commitment. Items it backed have nothing behind them until another one covers them."""
        return do('withdraw_commitment', commitment_id=commitment_id, via=VIA)

    @server.tool()
    def add_item(kind: Literal['seen', 'common sense', 'commitment', 'writer', 'added'], source: str, words: str,
                 exact_form: str | None = None, statement_id: int | None = None, opposite: bool = False,
                 commitment_id: int | None = None, new_words: list[NewWord] = []) -> dict:
        """Put something in the store. Give an exact form, or the id of a statement the store already holds
        (with opposite=true for its opposite). `source` says who saw it or where it comes from; the kind `writer` is
        for what the user says in their own name, `added` for a link that you supply yourself. To speak against
        relying on item 7, deny it: (not Item7), or (=> Reason (not Item7))."""
        return do('add_item', kind=kind, source=source, words=words, exact_form=exact_form, statement_id=statement_id,
                  opposite=opposite, commitment_id=commitment_id, new_words=[w.model_dump() for w in new_words], via=VIA)

    @server.tool()
    def change_item(item_id: int, used: bool | None = None, commitment_id: int | None = None) -> dict:
        """Switch an item off or on, or name the commitment that backs it (0 for none of its own). Switch an item off
        only if the user asks for that; what makes it unreliable goes in with add_item."""
        return do('change_item', item_id=item_id, used=used, commitment_id=commitment_id, via=VIA)

    @server.tool()
    def keep_argument(argument_id: int) -> dict:
        """Hold an argument in the store, so that its reasons count for every later question."""
        return do('keep_argument', argument_id=argument_id, via=VIA)

    @server.tool()
    def work_out(argument_id: int) -> dict:
        """Work out an argument: the map, the degree of faith in its point, and the journey that produced it."""
        found = do('work_out', argument_id=argument_id, via=VIA)
        return {**({'in_words': in_words(found['faith'])} if found.get('faith') else {}), **found}

    @server.prompt(title='Read a text')
    def read_a_text(text_id: str) -> str:
        """Read a text in the store, record it and work it out."""
        return f'{rulebook()}\n\nNow read text {text_id} by these rules, record the reading, work it out, and report the answer.'

    return server
