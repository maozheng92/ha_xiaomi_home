# -*- coding: utf-8 -*-
"""cuco.plug.cp1m reports voltage in tenths of a volt."""
from os import path
import pytest
import yaml

# pylint: disable=import-outside-toplevel, unused-argument

_SPEC_MODIFY = path.join(
    path.dirname(path.abspath(__file__)),
    '../custom_components/xiaomi_home/miot/specs/spec_modify.yaml')
_CP1M_V1 = 'urn:miot-spec-v2:device:outlet:0000A002:cuco-cp1m:1'
_CP1M_V2 = 'urn:miot-spec-v2:device:outlet:0000A002:cuco-cp1m:2'


def _voltage_rule(urn: str) -> dict:
    with open(_SPEC_MODIFY, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
    selected = data[urn]
    if isinstance(selected, str):
        selected = data[selected]
    return selected['prop.2.3']


def _voltage_prop(rule: dict):
    from types import SimpleNamespace
    from miot.miot_spec import MIoTSpecProperty

    return MIoTSpecProperty(
        spec={
            'iid': 3,
            'type': 'urn:miot-spec-v2:property:voltage:00000031:cuco-cp1m:1',
            'description': 'Voltage',
        },
        service=SimpleNamespace(iid=2),
        format_=rule['format'],
        access=['read', 'notify'],
        value_range=rule['value-range'],
        expr=rule['expr'])


@pytest.mark.github
@pytest.mark.parametrize('urn', [_CP1M_V1, _CP1M_V2])
def test_cp1m_voltage_is_divided_by_ten(urn):
    """2284 from the plug is 228.4 V, the same scale as cuco.plug.cp1md."""
    rule = _voltage_rule(urn)
    prop = _voltage_prop(rule)
    raw = prop.value_format(2284)
    shown = prop.value_precision(prop.eval_expr(raw))
    assert shown == 228.4
    assert prop.value_precision(prop.eval_expr(0)) == 0.0
