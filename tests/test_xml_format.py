#
# test_xml_format.py
#

import io

from openSM2sync.log_entry import LogEntry
from openSM2sync.text_formats.xml_format import XMLFormat


class TestXMLFormat:

    def test_log_entry_attribute_escaping(self):
        # A cloned card type name containing &, <, > and quotes used to
        # produce sync XML the other side could not parse (issue #320).
        card_type = "A & B <C> \"D\" 'E'"
        log_entry = LogEntry()
        log_entry["type"] = 22
        log_entry["time"] = 1234567890
        log_entry["card_t"] = card_type
        log_entry["tags"] = "tag & <1>"
        log_entry["name"] = "x & <y>"

        xml_format = XMLFormat()
        xml = xml_format.log_entries_header(1)
        xml += xml_format.repr_log_entry(log_entry)
        xml += xml_format.log_entries_footer()

        entries = list(xml_format.parse_log_entries(
            io.BytesIO(xml.encode("utf-8"))))
        # First item is the number_of_entries header value.
        assert entries[0] == "1"
        parsed = entries[1]
        assert parsed["type"] == 22
        assert parsed["time"] == 1234567890
        assert parsed["card_t"] == card_type
        assert parsed["tags"] == "tag & <1>"
        assert parsed["name"] == "x & <y>"

    def test_message_attribute_escaping(self):
        xml_format = XMLFormat()
        message = 'failed & <broken> "quoted"'
        parsed_message, traceback = xml_format.parse_message(
            xml_format.repr_message(message))
        assert parsed_message == message
        assert traceback is None
