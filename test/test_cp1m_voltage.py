# -*- coding: utf-8 -*-
"""cuco.plug.cp1m reports voltage and power ten times too large."""
from os import path
import pytest
import yaml

# pylint: disable=import-outside-toplevel, unused-argument

_SPEC_MODIFY = path.join(
    path.dirname(path.abspath(__file__)),
    '../custom_components/xiaomi_home/miot/specs/spec_modify.yaml')
_CP1M_V1 = 'urn:miot-spec-v2:device:outlet:0000A002:cuco-cp1m:1'
_CP1M_V2 = 'urn:miot-spec-v2:device:outlet:0000A002:cuco-cp1m:2'


def _rule(urn: str) -> dict:
    with open(_SPEC_MODIFY, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
    selected = data[urn]
    if isinstance(selected, str):
        selected = data[selected]
    return selected


def _prop(rule: dict, iid: int, siid: int, name: str, access: list):
    from types import SimpleNamespace
    from miot.miot_spec import MIoTSpecProperty

    return MIoTSpecProperty(
        spec={
            'iid': iid,
            'type': f'urn:miot-spec-v2:property:{name}:00000031:cuco-cp1m:1',
            'description': name,
        },
        service=SimpleNamespace(iid=siid),
        format_=rule['format'],
        access=access,
        value_range=rule['value-range'],
        expr=rule['expr'])


def _shown(prop, raw):
    return prop.value_precision(prop.eval_expr(prop.value_format(raw)))


@pytest.mark.github
@pytest.mark.parametrize('urn', [_CP1M_V1, _CP1M_V2])
def test_cp1m_voltage_is_divided_by_ten(urn):
    """2284 from the plug is 228.4 V, the same scale as cuco.plug.cp1md."""
    prop = _prop(_rule(urn)['prop.2.3'], 3, 2, 'voltage', ['read', 'notify'])
    assert _shown(prop, 2284) == 228.4
    assert _shown(prop, 0) == 0.0


@pytest.mark.github
@pytest.mark.parametrize('urn', [_CP1M_V1, _CP1M_V2])
def test_cp1m_power_is_divided_by_ten(urn):
    """639 from the plug is 63.9 W. The spec text marks this power as 10x."""
    prop = _prop(_rule(urn)['prop.4.1'], 1, 4, 'power', ['read', 'notify'])
    assert _shown(prop, 639) == 63.9
    assert _shown(prop, 0) == 0.0


@pytest.mark.github
@pytest.mark.parametrize('urn', [_CP1M_V1, _CP1M_V2])
def test_cp1m_current_unit_is_milliampere(urn):
    """281 from the plug is 281 mA, matching the Mi Home current reading."""
    assert _rule(urn)['prop.2.4']['unit'] == 'mA'
