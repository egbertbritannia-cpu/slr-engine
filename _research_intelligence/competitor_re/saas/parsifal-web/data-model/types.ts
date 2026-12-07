export type ExtractionFieldType = 'boolean' | 'string' | 'float' | 'integer' | 'date' | 'select_one' | 'select_many';
export type ArticleStatus = 'unclassified' | 'accepted' | 'rejected' | 'duplicated';

export interface DataExtractionField {
  id: number;
  name: string;
  fieldType: ExtractionFieldType;
  predefinedValues?: string[];
}
