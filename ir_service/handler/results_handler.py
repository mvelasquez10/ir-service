import logging

from ir_entities.session_scheme import SessionDocument


async def filter_results(session: SessionDocument) -> dict:
    try:
        logging.info(f'Filtering Session {session.id} results')

        results = session.results
        filtered_results = {
            'session_uid': results.get('session_uid', None),
            'session_date': results.get('session_date', None),
            'scenes': {}
        }

        for key, value in results.get('details', {}).items():
            if key == 'images':
                for data in value:
                    task_code = data.get('task_code', None)
                    filtered_results['scenes'][task_code] = {
                        'scene_uid': data.get('scene_uid', None),
                        'task_name': data.get('task_name', None),
                        'kpis': {}
                    }

            if key != 'kpis':
                continue

            for kpi in value:
                if kpi.get('name', None) == 'Summary':
                    filtered_results['session_result'] = kpi.get('result', None)

                    for task in kpi.get('results', []):
                        task_uid = task['entities'][1].get('uid', None)
                        task_entry = filtered_results['scenes'].get(task_uid, None)

                        if not task_entry:
                            continue

                        task_entry['scene_result'] = task.get('result', None)

                        for task_kpi in task.get('results', []):
                            task_kpi_name = task_kpi.get('name', None)
                            task_entry['kpis'][task_kpi_name] = {
                                'kpi_result': task_kpi.get('result', None),
                                'tasks': []
                            }

                            if task_kpi_name == 'Invasion F':
                                result = task_kpi.get('numerator', 0)
                                if result > 0:
                                    task_entry['kpis'][task_kpi_name]['tasks'].append({
                                        'result': result
                                    })
                            elif task_kpi_name == 'Llenado F':
                                result = int(task_kpi.get('denominator', 0)) - int(task_kpi.get('numerator', 0))
                                if result > 0:
                                    task_entry['kpis'][task_kpi_name]['tasks'].append({
                                        'result': result
                                    })

                            for sku_kpi in task_kpi.get('results', []):
                                if task_kpi_name == 'Frentes Esperadas':
                                    result = int(sku_kpi.get('target', 0)) - int(sku_kpi.get('numerator', 0))
                                    if result > 0:
                                        task_entry['kpis'][task_kpi_name]['tasks'].append({
                                            'product_name': sku_kpi['entities'][0].get('uid', None),
                                            'numerator': sku_kpi.get('numerator', 0),
                                            'target': int(sku_kpi.get('target', 0)),
                                            'result': result
                                        })
                                elif task_kpi_name == 'Posicion Esperada' and sku_kpi.get('name', None) == 'Charolas Esperadas':
                                    for tray_kpi in sku_kpi.get('results', []):
                                        if tray_kpi.get('score', None) == 'FAIL':
                                            task_entry['kpis'][task_kpi_name]['tasks'].append({
                                                'product_name': tray_kpi['entities'][0].get('uid', None),
                                                'target': tray_kpi.get('target', None)
                                            })

        return {
            'user': session.user,
            'client': session.client,
            'user_id': session.user_id,
            'session_id': session.id,
            'content': filtered_results
        }

    except Exception as e:
        logging.error(f'Error filtering session {session.id} results: {e}')
        return {}
